# Torsion — Writeup

- **Category:** `misc` (492 pts)
- **Flag:** `Shaastra{s3lf_r3wr1t1ng_0pc0d3s}`
- **Solver Script:** [solve.py](solve.py)
- **Chatbot Proof Link:** _(add shareable link if needed)_

## Root Cause & Program Analysis
`torsion.bf` is a 32-byte flag checker running on an 80×25 Befunge-93 torus (`befunge.py`):
1. **Input Loop (rows 6–7):** Reads 32 characters into row 1 (`g[1][1..32]`), verifies `len == 32` and EOF (`~1+!!`).
2. **Mixing Loop (rows 9–14):** Runs $t = 0 \dots 127$ (4 passes over the 32 bytes). At step $t$, `idx = t % 32` is updated in-place using its left/right neighbors, an internal keystream state `g[4][2]`, and **self-modifying instructions** at `(8, 10)` and `(4, 11)`. It also reads cells from the program grid itself so naive patching alters execution.
3. **Verification Loop (rows 16–20):** Checks each transformed byte in `g[1][1..32]` against nibble-encoded constants (`A`–`P` $\to 0\dots 15$) stored in rows 2 and 3.

## Step-by-Step Solution
1. Decode the 32 target bytes from rows 2–3 (`16 * (row2 - 'A') + (row3 - 'A')`).
2. Observe that the keystream `g[4][2]` depends only on $t$ and initial `137` (completely independent of user input), and at step $t$ the self-modifying cell values `(g[10][8], g[11][4])` depend only on the previous step's output `left = state[(idx - 1) % 32]`.
3. Invert steps $t = 127$ down to $0$ using DFS/backtracking over the 256 possible byte values at each step (pruning the final backward pass $t < 32$ to printable ASCII and `Shaastra{...}`).
4. Verify the recovered 32-character flag against the unmodified reference interpreter `befunge.run(src, flag) == "Correct!"`.

## Reproduce
```powershell
.\.venv\Scripts\python.exe misc\torsion\solve.py
```

## Tools & Libraries Used
- Python 3 (`.venv`)
- Reference interpreter `befunge.py`
- Custom backward Befunge step inverter + DFS in [solve.py](solve.py)
