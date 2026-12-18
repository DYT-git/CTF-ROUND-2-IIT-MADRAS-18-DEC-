"""Solve script for web/laggy_tetris (xorshift128+ Z3 recovery + Tetris beam search)."""

from __future__ import annotations

import time
from collections import deque

import requests
import z3

W, H = 10, 20
TARGET_LINES = 50
MAX_WINDOWS = 15
MAX_ACTIONS = 64
GARBAGE_EVERY = 2
OPENING_BAGS = 6
LEAKED_SCORES = 4
PIECES = b"IJLOSTZ"
MASK64 = (1 << 64) - 1

# Base cells per kind
BASE_CELLS = [
    ([(0, 1), (1, 1), (2, 1), (3, 1)], 4),  # I
    ([(0, 0), (0, 1), (1, 1), (2, 1)], 3),  # J
    ([(2, 0), (0, 1), (1, 1), (2, 1)], 3),  # L
    ([(1, 0), (2, 0), (1, 1), (2, 1)], 4),  # O
    ([(1, 0), (2, 0), (0, 1), (1, 1)], 3),  # S
    ([(1, 0), (0, 1), (1, 1), (2, 1)], 3),  # T
    ([(0, 0), (1, 0), (1, 1), (2, 1)], 3),  # Z
]


def precompute_cells():
    res = {}
    for k in range(7):
        base, n = BASE_CELLS[k]
        res[k] = []
        c = list(base)
        for r in range(4):
            res[k].append(tuple(c))
            if k != 3:
                c = [(n - 1 - p[1], p[0]) for p in c]
    return res


CELLS = precompute_cells()

KICK_JLSTZ = [
    [(0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)],
    [(0, 0), (1, 0), (1, 1), (0, -2), (1, -2)],
    [(0, 0), (1, 0), (1, -1), (0, 2), (1, 2)],
    [(0, 0), (1, 0), (1, -1), (0, 2), (1, 2)],
    [(0, 0), (1, 0), (1, 1), (0, -2), (1, -2)],
    [(0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)],
    [(0, 0), (-1, 0), (-1, -1), (0, 2), (-1, 2)],
    [(0, 0), (-1, 0), (-1, -1), (0, 2), (-1, 2)],
]

KICK_I = [
    [(0, 0), (-2, 0), (1, 0), (-2, -1), (1, 2)],
    [(0, 0), (-1, 0), (2, 0), (-1, 2), (2, -1)],
    [(0, 0), (-1, 0), (2, 0), (-1, 2), (2, -1)],
    [(0, 0), (2, 0), (-1, 0), (2, 1), (-1, -2)],
    [(0, 0), (2, 0), (-1, 0), (2, 1), (-1, -2)],
    [(0, 0), (1, 0), (-2, 0), (1, -2), (-2, 1)],
    [(0, 0), (1, 0), (-2, 0), (1, -2), (-2, 1)],
    [(0, 0), (-2, 0), (1, 0), (-2, -1), (1, 2)],
]


class Rng:
    def __init__(self, s0: int, s1: int) -> None:
        self.s = [s0 & MASK64, s1 & MASK64]

    def clone(self) -> Rng:
        return Rng(self.s[0], self.s[1])

    def next(self) -> int:
        s1 = self.s[0]
        s0 = self.s[1]
        self.s[0] = s0
        s1 = (s1 ^ ((s1 << 23) & MASK64)) & MASK64
        self.s[1] = (s1 ^ s0 ^ (s1 >> 18) ^ (s0 >> 5)) & MASK64
        return (self.s[1] + s0) & MASK64

    def below(self, n: int) -> int:
        return ((self.next() >> 11) * n) >> 53


def make_bag(rng: Rng) -> list[int]:
    b = [0, 1, 2, 3, 4, 5, 6]
    for i in range(6, 0, -1):
        j = rng.below(i + 1)
        b[i], b[j] = b[j], b[i]
    return b


def recover_rng_state(scores: list[int], deal_str: str) -> Rng:
    """Recover exact 128-bit xorshift128+ state from 4 leaked top-52-bit scores + opening deal."""
    s0_init = z3.BitVec("s0", 64)
    s1_init = z3.BitVec("s1", 64)
    solver = z3.Solver()
    s0, s1 = s0_init, s1_init
    for sc in scores:
        x = s0
        y = s1
        s0 = y
        x = x ^ (x << 23)
        s1 = x ^ y ^ z3.LShR(x, 18) ^ z3.LShR(y, 5)
        out = s1 + y
        solver.add(z3.LShR(out, 12) == sc)

    while solver.check() == z3.sat:
        m = solver.model()
        a = m[s0_init].as_long()
        b = m[s1_init].as_long()
        rng = Rng(a, b)
        got_scores = [rng.next() >> 12 for _ in range(len(scores))]
        if got_scores == scores:
            got_deal = "".join(chr(PIECES[p]) for _ in range(OPENING_BAGS) for p in make_bag(rng))
            if got_deal == deal_str:
                return Rng(a, b)
        solver.add(z3.Or(s0_init != a, s1_init != b))
    raise RuntimeError("Could not recover RNG state")


def fits(board: list[list[int]], kind: int, rot: int, x: int, y: int) -> bool:
    for cx, cy in CELLS[kind][rot]:
        nx, ny = x + cx, y + cy
        if nx < 0 or nx >= W or ny < 0 or ny >= H or board[ny][nx] != 0:
            return False
    return True


def try_rotate(board: list[list[int]], kind: int, rot: int, x: int, y: int, cw: bool) -> tuple[int, int, int]:
    if kind == 3:
        return rot, x, y
    to = (rot + 1) % 4 if cw else (rot + 3) % 4
    idx = rot * 2 + (0 if cw else 1)
    table = KICK_I if kind == 0 else KICK_JLSTZ
    for kx, ky in table[idx]:
        nx, ny = x + kx, y - ky
        if fits(board, kind, to, nx, ny):
            return to, nx, ny
    return rot, x, y


def all_placements_bfs(board: list[list[int]], kind: int, start_rot: int = 0, start_x: int = 3, start_y: int = 0):
    """Find shortest action sequence (L/R/X/Z + 'H') for every reachable resting placement."""
    # Since pieces spawn at y=0 and we want minimal actions before 'H', BFS over (rot, x, y) using L, R, X, Z, D
    if not fits(board, kind, start_rot, start_x, start_y):
        return []
    start = (start_rot, start_x, start_y)
    seen = {start: ""}
    q = deque([start])
    # Collect unique final resting (rot, drop_x, drop_y) -> shortest seq + 'H'
    best_final: dict[tuple[int, int, int], str] = {}
    while q:
        r, x, y = q.popleft()
        seq = seen[(r, x, y)]
        # Hard drop from (r, x, y)
        dy = y
        while fits(board, kind, r, x, dy + 1):
            dy += 1
        final_key = (r, x, dy)
        cand = seq + "H"
        if final_key not in best_final or len(cand) < len(best_final[final_key]):
            best_final[final_key] = cand
        if len(seq) >= 9:
            continue
        # Try L, R, X, Z
        for ch, nr, nx, ny in [
            ("L", r, x - 1, y),
            ("R", r, x + 1, y),
            ("X", *try_rotate(board, kind, r, x, y, True)),
            ("Z", *try_rotate(board, kind, r, x, y, False)),
        ]:
            st = (nr, nx, ny)
            if fits(board, kind, nr, nx, ny) and st not in seen:
                seen[st] = seq + ch
                q.append(st)
    return [(k[0], k[1], k[2], seq) for k, seq in best_final.items()]


def apply_lock(board: list[list[int]], kind: int, rot: int, x: int, y: int) -> tuple[list[list[int]], int]:
    nb = [row[:] for row in board]
    for cx, cy in CELLS[kind][rot]:
        nb[y + cy][x + cx] = kind + 1
    kept = [row for row in nb if not all(c != 0 for c in row)]
    cleared = H - len(kept)
    while len(kept) < H:
        kept.insert(0, [0] * W)
    return kept, cleared


def eval_board(board: list[list[int]], cleared_now: int, total_lines: int) -> float:
    """Pierre Dellacherie-inspired Tetris evaluation + line progress bonus."""
    # Row transitions (borders count as filled)
    row_trans = 0
    for r in range(H):
        prev = 1
        for c in range(W):
            cur = 1 if board[r][c] != 0 else 0
            if cur != prev:
                row_trans += 1
            prev = cur
        if prev == 0:
            row_trans += 1

    # Column transitions & holes
    col_trans = 0
    holes = 0
    heights = [0] * W
    for c in range(W):
        prev = 1  # floor counts as filled below, wait: top is empty (0)
        prev = 0
        seen_block = False
        for r in range(H):
            cur = 1 if board[r][c] != 0 else 0
            if cur != prev:
                col_trans += 1
            prev = cur
            if cur:
                if not seen_block:
                    heights[c] = H - r
                    seen_block = True
            elif seen_block:
                holes += 1
        if prev == 0:
            col_trans += 1

    # Wells
    wells = 0
    for c in range(W):
        left_h = heights[c - 1] if c > 0 else H
        right_h = heights[c + 1] if c < W - 1 else H
        diff = min(left_h, right_h) - heights[c]
        if diff > 0:
            wells += diff * (diff + 1) // 2

    max_h = max(heights)
    return (
        cleared_now * 10.0
        + total_lines * 2.0
        - row_trans * 3.2
        - col_trans * 9.3
        - holes * 12.0
        - wells * 3.4
        - sum(heights) * 0.6
        - (max_h > 14) * 50.0
    )


class SimGame:
    """Exact mirror of Rust Game for deterministic offline planning."""

    def __init__(self, rng: Rng) -> None:
        self.rng = rng.clone()
        for _ in range(LEAKED_SCORES):
            self.rng.next()
        self.queue: deque[int] = deque()
        for _ in range(OPENING_BAGS):
            self.queue.extend(make_bag(self.rng))
        self.board = [[0] * W for _ in range(H)]
        self.lines = 0
        self.windows = 0
        self.status = "playing"
        self.cur_kind = 0
        self.cur_rot = 0
        self.cur_x = 3
        self.cur_y = 0
        self._spawn()

    def clone(self) -> SimGame:
        g = object.__new__(SimGame)
        g.rng = self.rng.clone()
        g.queue = deque(self.queue)
        g.board = [r[:] for r in self.board]
        g.lines = self.lines
        g.windows = self.windows
        g.status = self.status
        g.cur_kind = self.cur_kind
        g.cur_rot = self.cur_rot
        g.cur_x = self.cur_x
        g.cur_y = self.cur_y
        return g

    def _spawn(self) -> None:
        if not self.queue:
            self.queue.extend(make_bag(self.rng))
        self.cur_kind = self.queue.popleft()
        self.cur_rot, self.cur_x, self.cur_y = 0, 3, 0
        if not fits(self.board, self.cur_kind, self.cur_rot, self.cur_x, self.cur_y):
            self.status = "lost"

    def end_window(self) -> None:
        if self.status != "playing":
            return
        if fits(self.board, self.cur_kind, self.cur_rot, self.cur_x, self.cur_y + 1):
            self.cur_y += 1
        else:
            self.board, cl = apply_lock(self.board, self.cur_kind, self.cur_rot, self.cur_x, self.cur_y)
            self.lines += cl
            if self.lines >= TARGET_LINES:
                self.status = "won"
                return
            self._spawn()
            if self.status != "playing":
                return
        self.windows += 1
        if self.windows % GARBAGE_EVERY == 0:
            hole = self.rng.below(W)
            if any(c != 0 for c in self.board[0]):
                self.status = "lost"
                return
            self.board = self.board[1:] + [[0 if i == hole else 8 for i in range(W)]]
            if not fits(self.board, self.cur_kind, self.cur_rot, self.cur_x, self.cur_y):
                if fits(self.board, self.cur_kind, self.cur_rot, self.cur_x, self.cur_y - 1):
                    self.cur_y -= 1
                else:
                    self.status = "lost"
                    return
        if self.windows >= MAX_WINDOWS:
            self.status = "lost"


def plan_winning_windows(rng: Rng) -> list[str]:
    """Plan <= 15 windows of <= 64 actions that reach >= 50 lines."""
    g = SimGame(rng)
    windows: list[str] = []

    for w_idx in range(MAX_WINDOWS):
        actions_parts: list[str] = []
        used = 0
        while used < MAX_ACTIONS and g.status == "playing":
            # Look ahead 2 pieces via greedy+1-ply beam on top 6 placements
            opts = all_placements_bfs(g.board, g.cur_kind, g.cur_rot, g.cur_x, g.cur_y)
            opts = [o for o in opts if used + len(o[3]) <= MAX_ACTIONS]
            if not opts:
                break

            # Score all 1-ply candidates, then refine top 8 with 2nd piece lookahead
            scored = []
            for rot, x, y, seq in opts:
                nb, cl = apply_lock(g.board, g.cur_kind, rot, x, y)
                if g.lines + cl >= TARGET_LINES:
                    actions_parts.append(seq)
                    g.board = nb
                    g.lines += cl
                    g.status = "won"
                    windows.append("".join(actions_parts))
                    return windows
                s1 = eval_board(nb, cl, g.lines + cl) - len(seq) * 0.4
                scored.append((s1, rot, x, y, seq, nb, cl))
            scored.sort(key=lambda item: item[0], reverse=True)

            if not g.queue:
                g.queue.extend(make_bag(g.rng))
            next_kind = g.queue[0]

            best_choice = scored[0]
            best_score = -1e18
            for _, rot, x, y, seq, nb, cl in scored[:8]:
                opts2 = all_placements_bfs(nb, next_kind)
                if not opts2:
                    continue
                best2 = max(
                    eval_board(apply_lock(nb, next_kind, r2, x2, y2)[0],
                               cl + apply_lock(nb, next_kind, r2, x2, y2)[1],
                               g.lines + cl + apply_lock(nb, next_kind, r2, x2, y2)[1])
                    - (len(seq) + len(s2)) * 0.35
                    for r2, x2, y2, s2 in opts2
                )
                if best2 > best_score:
                    best_score = best2
                    best_choice = (_, rot, x, y, seq, nb, cl)

            _, rot, x, y, seq, nb, cl = best_choice
            actions_parts.append(seq)
            used += len(seq)
            g.board = nb
            g.lines += cl
            g._spawn()

        w_str = "".join(actions_parts)
        windows.append(w_str)
        if g.status == "won":
            return windows
        g.end_window()
        if g.status == "won":
            return windows
        if g.status == "lost":
            raise RuntimeError(f"Lost during planning at window {w_idx + 1}, lines={g.lines}")

    raise RuntimeError(f"Did not reach 50 lines in {MAX_WINDOWS} windows (got {g.lines})")


def selftest() -> None:
    # Verify Rust rng_vector test: state (1, 2) -> 8388645
    r = Rng(1, 2)
    assert r.next() == 8388645
    # Verify Z3 recovery + planner on 5 synthetic seeds
    for idx in range(1, 6):
        test_rng = Rng(0x123456789ABCDEF0 ^ (idx * 0x9E3779B97F4A7C15), 0x0FEDCBA987654321 ^ (idx * 0xBF58476D1CE4E5B9))
        scores = [test_rng.next() >> 12 for _ in range(LEAKED_SCORES)]
        deal = "".join(chr(PIECES[p]) for _ in range(OPENING_BAGS) for p in make_bag(test_rng))
        rec = recover_rng_state(scores, deal)
        wins = plan_winning_windows(rec)
        print(f"Self-test {idx}/5 passed! {len(wins)} windows, actions={sum(len(w) for w in wins)}")


def solve_remote(base_url: str = "http://34.14.161.157:8081") -> None:
    t0 = time.monotonic()
    r = requests.post(f"{base_url}/api/start", json={}, timeout=10)
    r.raise_for_status()
    data = r.json()
    token = data["token"]
    deal = data["deal"]
    scores = data["scores"]
    print(f"Started session, leaked scores={scores}")

    rng = recover_rng_state(scores, deal)
    windows = plan_winning_windows(rng)
    print(f"Planned winning sequence: {len(windows)} windows")

    # Wait until len(windows) * 2.0s - 0.2s has elapsed since /api/start
    need_sec = len(windows) * 2.0 - 0.15
    elapsed = time.monotonic() - t0
    if elapsed < need_sec:
        wait = need_sec - elapsed
        print(f"Waiting {wait:.2f}s for lag windows to flush...")
        time.sleep(wait)

    resp = requests.post(
        f"{base_url}/api/play",
        json={"token": token, "windows": windows},
        timeout=15,
    )
    print("Status:", resp.status_code)
    print(resp.json())


if __name__ == "__main__":
    selftest()
    solve_remote()
