"""Solve script for misc/torsion (invert 128 reversible self-modifying Befunge rounds with backtracking)."""

from __future__ import annotations

import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ATT_DIR = HERE / "attachments" / "torsion"
sys.path.insert(0, str(ATT_DIR))

import befunge  # noqa: E402

SRC = (ATT_DIR / "torsion.bf").read_text(encoding="utf-8")
G0 = befunge.load(SRC)


def eval_single_step(t: int, old_val: int, left: int, right: int, k_prev: int, d8_10: int, op4_11: int) -> tuple[int, int]:
    """Run one iteration of torsion.bf's mixing loop from (t, old_val, left, right, k_prev, d8_10, op4_11)."""
    g = befunge.load(SRC)
    idx = t % 32
    g[4][1] = t
    g[4][2] = k_prev
    g[4][4] = left
    g[4][5] = right
    g[4][6] = idx
    g[1][idx + 1] = old_val
    g[10][8] = d8_10
    g[11][4] = op4_11

    st: list[int] = []
    x, y, dx, dy = 48, 9, 1, 0
    pop = lambda: st.pop() if st else 0
    for _ in range(1000):
        c = g[y][x]
        ch = chr(c) if 0 <= c < 0x110000 else " "
        if ch.isdigit():
            st.append(c - 48)
        elif ch == "+":
            b, a = pop(), pop(); st.append(a + b)
        elif ch == "-":
            b, a = pop(), pop(); st.append(a - b)
        elif ch == "*":
            b, a = pop(), pop(); st.append(a * b)
        elif ch == "/":
            b, a = pop(), pop(); st.append(int(a / b) if b else 0)
        elif ch == "%":
            b, a = pop(), pop(); st.append(int(math.fmod(a, b)) if b else 0)
        elif ch == "!":
            st.append(int(pop() == 0))
        elif ch == "`":
            b, a = pop(), pop(); st.append(int(a > b))
        elif ch in "><^v":
            dx, dy = {">": (1, 0), "<": (-1, 0), "^": (0, -1), "v": (0, 1)}[ch]
        elif ch == ":":
            v = pop(); st += [v, v]
        elif ch == "\\":
            b, a = pop(), pop(); st += [b, a]
        elif ch == "$":
            pop()
        elif ch == "g":
            yy, xx = pop(), pop()
            st.append(g[yy][xx] if 0 <= xx < 80 and 0 <= yy < 25 else 0)
        elif ch == "p":
            yy, xx, v = pop(), pop(), pop()
            if 0 <= xx < 80 and 0 <= yy < 25:
                g[yy][xx] = v
            if x == 26 and y == 12:
                return g[4][3], g[4][2]
        x = (x + dx) % 80
        y = (y + dy) % 25
    raise RuntimeError("Step did not finish")


def next_smc(new_val_prev: int) -> tuple[int, int]:
    """Compute self-modifying cells g[10][8] and g[11][4] produced from previous new_val."""
    g = befunge.load(SRC)
    g[4][3] = new_val_prev
    st: list[int] = []
    x, y, dx, dy = 48, 11, 1, 0
    pop = lambda: st.pop() if st else 0
    for _ in range(100):
        c = g[y][x]
        ch = chr(c) if 0 <= c < 0x110000 else " "
        if ch.isdigit():
            st.append(c - 48)
        elif ch == "+":
            b, a = pop(), pop(); st.append(a + b)
        elif ch == "-":
            b, a = pop(), pop(); st.append(a - b)
        elif ch == "*":
            b, a = pop(), pop(); st.append(a * b)
        elif ch == "/":
            b, a = pop(), pop(); st.append(int(a / b) if b else 0)
        elif ch == "%":
            b, a = pop(), pop(); st.append(int(math.fmod(a, b)) if b else 0)
        elif ch in "><^v":
            dx, dy = {">": (1, 0), "<": (-1, 0), "^": (0, -1), "v": (0, 1)}[ch]
        elif ch == "g":
            yy, xx = pop(), pop(); st.append(g[yy][xx])
        elif ch == "p":
            yy, xx, v = pop(), pop(), pop()
            g[yy][xx] = v
            if x == 34 and y == 12:
                return g[10][8], g[11][4]
        x = (x + dx) % 80
        y = (y + dy) % 25
    raise RuntimeError("SMC failed")


def main() -> None:
    r2 = "".join(chr(c) for c in G0[2][1:33])
    r3 = "".join(chr(c) for c in G0[3][1:33])
    init_state = [(ord(a) - 65) * 16 + (ord(b) - 65) for a, b in zip(r2, r3)]

    k_prev_list = []
    k = 137
    for t in range(128):
        k_prev_list.append(k)
        _, k = eval_single_step(t, 0, 0, 0, k, G0[10][8], G0[11][4])

    # Precompute inverse table per (t, left, right, target) -> list of old_vals
    smc_cache = {v: next_smc(v) for v in range(256)}
    known_prefix = b"Shaastra{"

    def dfs(t: int, state: list[int]) -> bytes | None:
        if t < 0:
            return bytes(state)
        idx = t % 32
        target_val = state[idx]
        left = state[(idx - 1) % 32]
        right = state[(idx + 1) % 32]
        d8_10, op4_11 = (G0[10][8], G0[11][4]) if t == 0 else smc_cache[left]

        cands = []
        # In the final backward round (t < 32), restrict to printable ASCII & known Shaastra{...} wrapper
        if t < 32:
            if idx < len(known_prefix):
                search_space = [known_prefix[idx]]
            elif idx == 31:
                search_space = [ord("}")]
            else:
                search_space = list(range(32, 127))
        else:
            search_space = list(range(256))

        for cand in search_space:
            new_v, _ = eval_single_step(t, cand, left, right, k_prev_list[t], d8_10, op4_11)
            if new_v == target_val:
                cands.append(cand)

        for cand in cands:
            nxt = state[:]
            nxt[idx] = cand
            res = dfs(t - 1, nxt)
            if res is not None:
                return res
        return None

    flag_bytes = dfs(127, init_state)
    if flag_bytes is None:
        raise RuntimeError("No valid flag found")
    flag = flag_bytes.decode("ascii")
    print("Recovered flag:", flag)
    out = befunge.run(SRC, flag)
    print("befunge.py verification:", out)
    assert out == "Correct!"


if __name__ == "__main__":
    main()
