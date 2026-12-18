# Git World — Writeup

- **Category:** `osint` (20 pts)
- **Flag:** `Shaastra{m@ster_!n_g1t_commit}`
- **Solver Script:** [solve.py](solve.py)
- **Chatbot Proof Link:** _(add shareable link if needed)_

## Challenge Summary
`small_folder.zip` contains a local Git repository (`gitquestion/`) whose current working tree only shows a welcome message in `msg.txt`, while the flag is split across commit history and another branch.

## Step-by-Step Solution
1. Extracted `small_folder.zip` and ran `git log --all -p` and `git show-ref` inside `gitquestion/`.
2. Located all three flag fragments:
   - **Part 1 (commit `9033644`, `"seventh commit"` on `master`):** `Here is the flag for you: Shaastra{m@` (later removed in the eighth commit).
   - **Part 2 (commit `5f1fc36`, `"fourth commit"`, message `"This Commit helps you find 2nd part of flag"`):** Author metadata `Author: ster_!n <ster--n@gitworld.example>`.
   - **Part 3 (commit `f1d52f5`, `"last commit"` on the `side` branch):** `flag.txt` contains `And here is the last part: _g1t_commit}`.
3. Concatenated the three pieces into `Shaastra{m@ster_!n_g1t_commit}`.

## Reproduce
```powershell
.\.venv\Scripts\python.exe osint\git_world\solve.py
```

## Tools Used
- `git` (`git log --all -p`, `git show`, `git show-ref`)
- Python 3 (`.venv`) in [solve.py](solve.py)
