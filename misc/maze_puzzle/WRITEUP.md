# Maze_puzzle — Writeup

- **Category:** `misc` (96 pts)
- **Flag:** `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}`
- **Solver Script:** [solve.py](solve.py)
- **Chatbot Proof Link:** _(add shareable link if needed)_

## Challenge Summary
`nc 34.14.161.157 5002` serves an interactive text labyrinth accepting single-letter moves (`w`, `s`, `a`, `d`). Each move either hits a wall, transitions to an adjacent coordinate (`Moved. (exits: N)`), or triggers a fatal trap (`You're trapped!`) that closes the connection.

## Step-by-Step Solution
1. Maintain a coordinate graph `(x, y)` starting at `(0, 0)`, tracking confirmed safe edges (`adj`), walls (`known_walls`), and fatal trap edges (`known_traps`).
2. Explore untried directions systematically with BFS shortest-path navigation between explored nodes.
3. Whenever a move triggers a trap and drops the connection, record `(x, y, dir)` in `known_traps`, reconnect, and replay the shortest known safe path back to continue exploring.
4. Reaching `(12, 11) --s--> (12, 12)` reaches the exit and prints the flag.

## Reproduce
```powershell
.\.venv\Scripts\python.exe misc\maze_puzzle\solve.py
```

## Tools & Libraries Used
- Python 3 (`.venv`), `socket`, `collections.deque`
