# Laggy Tetris — Writeup

- **Category:** `web` (500 pts)
- **Flag:** `Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}`
- **Solver Script:** [solve.py](solve.py)
- **Chatbot Proof Link:** _(add shareable link if needed)_

## Root Cause
Inspecting the distributed Rust source (`laggy-tetris/engine/src/lib.rs` and `server/src/main.rs`):
1. Each `POST /api/start` creates a 128-bit PRNG `Rng` (**xorshift128+**) from the session seed and returns:
   - `scores`: 4 consecutive outputs `rng.next() >> 12` (52 bits each = **208 leaked bits** for a 128-bit state).
   - `deal`: the first 6 shuffled 7-bags (`42` pieces).
   - Constraints: clear `50` lines within `15` lag windows (`2000 ms` per window, max `64` actions `L/R/X/Z/D/H` per window, garbage row added every 2nd window).
2. Because `xorshift128+` has only 128 bits of internal state, 4 top-52-bit outputs uniquely determine `(s0, s1)`, allowing complete prediction of every future piece and every garbage-row hole for the entire game.

## Step-by-Step Solution
1. Call `POST http://34.14.161.157:8081/api/start` to get `token`, `scores`, and `deal`.
2. Model `xorshift128+` with Z3 (`BitVec("s0", 64)`, `BitVec("s1", 64)`), constrain `LShR(out_i, 12) == scores[i]` for all 4 scores, and verify candidate states against the 42-piece `deal`.
3. Port the exact Rust SRS Tetris engine (`KICK_I`, `KICK_JLSTZ`, bag shuffling, garbage holes, gravity) into Python.
4. Run a 2-ply lookahead planner with Pierre Dellacherie board evaluation (`row_transitions`, `col_transitions`, `holes`, `wells`, `heights`, `cleared_now`) to produce a winning sequence clearing `50` lines in `8` windows (`<= 64` actions each).
5. Wait for the `8` lag windows (`~16s`, accounting for server `500 ms` jitter tolerance) and submit `POST /api/play` to receive `status: "won"` and the flag.

## Reproduce
```powershell
.\.venv\Scripts\python.exe web\laggy_tetris\solve.py
```

## Tools & Libraries Used
- Python 3 (`.venv`)
- `z3-solver` (`BitVec`, `LShR`)
- `requests`
- Custom Python SRS Tetris engine & Pierre Dellacherie planner in [solve.py](solve.py)
