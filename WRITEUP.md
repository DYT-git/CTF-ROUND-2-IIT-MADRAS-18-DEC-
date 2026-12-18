# Shaastra CTF Prelims Round 2 — Final Writeup, Tools & Scripts

- **Team:** `D-CRYPT`
- **Event:** Shaastra CTF Prelims Round 2
- **PDF Writeup:** [D-CRYPT_Shaastra_Round2_Writeup.pdf](D-CRYPT_Shaastra_Round2_Writeup.pdf)

This repository contains the challenge statements (`PROBLEM.md`), deterministic solve scripts (`solve.py`), writeups (`WRITEUP.md`), and reusable utilities (`scripts/`) for **Team D-CRYPT** in **Shaastra CTF Prelims Round 2**. Raw attachments, binaries, credentials, team tokens, and local scratch files are excluded via [.gitignore](.gitignore).

## Solved Challenges Summary (11 Solved)

| Category | Challenge | Pts | Status | Flag | Writeup | Solver |
|---|---|---:|---|---|---|---|
| `crypto` | Time Capsule | 21 | Solved & Verified | `Shaastra{time.is.not.a.secret.key.2b9f}` | [WRITEUP.md](crypto/time_capsule/WRITEUP.md) | [solve.py](crypto/time_capsule/solve.py) |
| `crypto` | Constant Time | 192 | Solved & Verified | `Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}` | [WRITEUP.md](crypto/constant_time/WRITEUP.md) | [solve.py](crypto/constant_time/solve.py) |
| `crypto` | Quorum | 263 | Solved & Verified | `Shaastra{never.zero.is.never.random.c58e}` | [WRITEUP.md](crypto/quorum/WRITEUP.md) | [solve.py](crypto/quorum/solve.py) |
| `misc` | Maze_puzzle | 96 | Solved & Verified | `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}` | [WRITEUP.md](misc/maze_puzzle/WRITEUP.md) | [solve.py](misc/maze_puzzle/solve.py) |
| `misc` | Torsion | 492 | Solved & Verified | `Shaastra{s3lf_r3wr1t1ng_0pc0d3s}` | [WRITEUP.md](misc/torsion/WRITEUP.md) | [solve.py](misc/torsion/solve.py) |
| `osint` | Git World | 20 | Solved & Verified | `Shaastra{m@ster_!n_g1t_commit}` | [WRITEUP.md](osint/git_world/WRITEUP.md) | [solve.py](osint/git_world/solve.py) |
| `osint` | Scan Mania | 200 | Solved & Verified | `Shaastra{Th!s_1s_the_fl@g}` | [WRITEUP.md](osint/scan_mania/WRITEUP.md) | [solve.py](osint/scan_mania/solve.py) |
| `osint` | Judgment Day | 263 | Solved & Verified | `Shaastra{end.of.the.world.secret}` | [WRITEUP.md](osint/judgment_day/WRITEUP.md) | [solve.py](osint/judgment_day/solve.py) |
| `web` | Php Login | 153 | Solved | `Shaastra{w0w_u_g03_y03r_a45w3r}` | [WRITEUP.md](web/php_login/WRITEUP.md) | — |
| `web` | 404 | 300 | Solved | `Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}` | [WRITEUP.md](web/404/WRITEUP.md) | — |
| `web` | Laggy Tetris | 500 | Solved & Verified | `Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}` | [WRITEUP.md](web/laggy_tetris/WRITEUP.md) | [solve.py](web/laggy_tetris/solve.py) |

### Open / Remaining Challenges
- `osint/every_clue_counts` — [PROBLEM.md](osint/every_clue_counts/PROBLEM.md) · [notes](osint/every_clue_counts/WRITEUP.md)
- `web/aetherion_dynamics` — [PROBLEM.md](web/aetherion_dynamics/PROBLEM.md)
- `misc/bananino` — [PROBLEM.md](misc/bananino/PROBLEM.md)
- `pwn/error_404` — [PROBLEM.md](pwn/error_404/PROBLEM.md)
- `pwn/dynasty` — [PROBLEM.md](pwn/dynasty/PROBLEM.md)

---

## Tools & Techniques Used

### Tools
- **Python 3 (`.venv`)** — `pycryptodome`, `z3-solver`, `requests`, `pwntools`
- **PowerShell `curl.exe` & Browser DevTools** — HTTP probing, headers (`Server`, `Set-Cookie`), `localStorage` inspection (`nf_tok`, `nf_vault`)
- **WSL (`bash`, `debugfs`, `ffuf`)** — ext filesystem extraction (`scan_mania`), directory fuzzing
- **`git`** — multi-branch history & PR patch forensics (`git_world`, `judgment_day`)

### Technique Matrix

| Technique | Challenge(s) |
|---|---|
| Timestamp-seeded AES-CBC millisecond brute force | `crypto/time_capsule` |
| `GF(2)`-affine AES S-box inversion (`L^-1` Gaussian elimination) | `crypto/constant_time` |
| Non-zero Shamir coefficient elimination over `GF(2^8)` | `crypto/quorum` |
| `xorshift128+` Z3 state recovery + Pierre Dellacherie Tetris planner | `web/laggy_tetris` |
| JSON duplicate-key injection (`"visibility":"internal"`) & vault triage API | `web/404` |
| PHP MD5 magic-hash loose comparison (`0e...`) | `web/php_login` |
| Self-modifying Befunge-93 backward inversion + DFS | `misc/torsion` |
| Incremental BFS labyrinth mapping with trap recovery | `misc/maze_puzzle` |
| Git history/branch digging & deleted-PR `.patch` secret recovery | `osint/git_world`, `osint/judgment_day` |
| Ext partition extraction + nested Base64 EXIF + HEIC inspection | `osint/scan_mania` |

---

## Reusable Workspace Tools (`scripts/` & `CHEATSHEET.md`)

| File | Purpose |
|---|---|
| [scripts/ctf_helpers.py](scripts/ctf_helpers.py) | Common helpers for flag regex search, string extraction, XOR, Caesar/ROT13, Base64/32/Hex decoding, RSA math, and hashing. |
| [scripts/pack_challenge_txt.py](scripts/pack_challenge_txt.py) | Packs a local challenge folder (`PROBLEM.md` + `attachments/`) into a single `.txt` file. |
| [scripts/kctf_pow.py](scripts/kctf_pow.py) | Standard Google kCTF Proof-of-Work solver utility. |
| [CHEATSHEET.md](CHEATSHEET.md) | Quick reference playbooks by CTF category. |

## Running Solvers Locally
```powershell
.\.venv\Scripts\python.exe crypto\time_capsule\solve.py
```
