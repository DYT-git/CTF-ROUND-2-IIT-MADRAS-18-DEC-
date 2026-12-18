"""Solve script for misc/maze_puzzle (incremental graph exploration with trap avoidance)."""

from __future__ import annotations

import socket
from collections import deque

HOST = "34.14.161.157"
PORT = 5002
DIRS = {
    "w": (0, -1),
    "s": (0, 1),
    "a": (-1, 0),
    "d": (1, 0),
}
OPP = {"w": "s", "s": "w", "a": "d", "d": "a"}


class MazeConn:
    def __init__(self) -> None:
        self.sock = socket.create_connection((HOST, PORT), timeout=6)
        self.sock.settimeout(4)
        self.buf = ""
        self.banner = self._read_until_prompt()

    def _read_until_prompt(self) -> str:
        while "Move>" not in self.buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                out = self.buf
                self.buf = ""
                return out
            self.buf += chunk.decode("utf-8", errors="replace")
        idx = self.buf.index("Move>") + len("Move>")
        out = self.buf[:idx]
        self.buf = self.buf[idx:]
        return out

    def move(self, d: str) -> str:
        self.sock.sendall((d + "\n").encode())
        return self._read_until_prompt()

    def close(self) -> None:
        try:
            self.sock.close()
        except Exception:
            pass


def main() -> None:
    # First inspect sample responses for wall / move / trap
    known_walls: set[tuple[int, int, str]] = set()
    known_traps: set[tuple[int, int, str]] = set()
    adj: dict[tuple[int, int], dict[str, tuple[int, int]]] = {(0, 0): {}}
    visited: set[tuple[int, int]] = {(0, 0)}

    def replay_to(target: tuple[int, int]) -> tuple[MazeConn, tuple[int, int]]:
        # BFS shortest safe path from (0,0) to target
        q = deque([((0, 0), "")])
        seen = {(0, 0)}
        path = None
        while q:
            pos, p = q.popleft()
            if pos == target:
                path = p
                break
            for d, nxt in adj.get(pos, {}).items():
                if nxt not in seen:
                    seen.add(nxt)
                    q.append((nxt, p + d))
        if path is None:
            raise RuntimeError(f"No safe path to {target}")
        conn = MazeConn()
        for ch in path:
            resp = conn.move(ch)
            if "Shaastra{" in resp:
                print("FOUND ON REPLAY:\n", resp)
                raise SystemExit(0)
        return conn, target

    # Explore DFS/BFS iteratively
    frontier = deque([(0, 0)])
    conn = MazeConn()
    print("Banner:", conn.banner.strip())
    cur = (0, 0)

    while frontier:
        # Find any node in frontier with an untried direction
        node = frontier[0]
        untried = [
            d for d in DIRS
            if (node[0], node[1], d) not in known_walls
            and (node[0], node[1], d) not in known_traps
            and d not in adj.get(node, {})
        ]
        if not untried:
            frontier.popleft()
            continue

        if cur != node:
            # Walk safely via BFS on current conn if connected, else reconnect
            q = deque([(cur, "")])
            seen = {cur}
            path = None
            while q:
                pos, p = q.popleft()
                if pos == node:
                    path = p
                    break
                for d, nxt in adj.get(pos, {}).items():
                    if nxt not in seen:
                        seen.add(nxt)
                        q.append((nxt, p + d))
            if path is None:
                conn.close()
                conn, cur = replay_to(node)
            else:
                for ch in path:
                    conn.move(ch)
                cur = node

        d = untried[0]
        dx, dy = DIRS[d]
        nxt = (cur[0] + dx, cur[1] + dy)
        resp = conn.move(d)
        low = resp.lower()

        if "shaastra{" in low:
            print(f"FLAG FOUND at {cur} + {d} -> {nxt}!\n{resp}")
            conn.close()
            return

        if "move>" not in low or "die" in low or "dead" in low or "fall" in low or "trap" in low or "game over" in low or "end" in low:
            print(f"TRAP at {cur} + {d}: {resp.strip()!r}")
            known_traps.add((cur[0], cur[1], d))
            conn.close()
            conn, cur = replay_to((0, 0))
            continue

        if "wall" in low or "blocked" in low or "bump" in low or "can't" in low or "cannot" in low:
            known_walls.add((cur[0], cur[1], d))
            continue

        # Successful move!
        adj.setdefault(cur, {})[d] = nxt
        adj.setdefault(nxt, {})[OPP[d]] = cur
        if nxt not in visited:
            visited.add(nxt)
            frontier.append(nxt)
            print(f"Moved {cur} --{d}--> {nxt}: {resp.strip()!r}")
        cur = nxt

    conn.close()
    print("Exploration finished without finding flag; visited:", len(visited))


if __name__ == "__main__":
    main()
