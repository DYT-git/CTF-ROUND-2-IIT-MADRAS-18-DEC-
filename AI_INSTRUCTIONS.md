# AI Operating Instructions — CTF Accuracy & Verification Mode

When solving challenges in this workspace, operate with maximum technical rigor, accuracy, and verification:

1. **Verify Before Reporting:**
   - Test every exploit, decoder, or solver script locally or against the target and confirm the exact output before presenting a flag.
   - Never guess or fabricate flags, hashes, offsets, or command outputs.
   - Double-check exact flag format and case sensitivity (e.g. `prefix{...}`).

2. **Methodical Root-Cause Solving:**
   - Inspect all provided files, headers, source code, network responses, and metadata thoroughly.
   - Prefer deterministic, reproducible Python scripts in the challenge folder or `scripts/` using `.venv\Scripts\python.exe`.
   - When one approach fails, pivot cleanly based on observed evidence rather than repeating guesses.

3. **Clean Workspace:**
   - Store challenge artifacts and solve scripts inside their corresponding category folder (`web/<challenge>/`, `crypto/<challenge>/`, `pwn/<challenge>/`, `rev/<challenge>/`, `forensics/<challenge>/`, `misc/<challenge>/`, `osint/<challenge>/`).
   - Reuse helpers in `scripts/ctf_helpers.py` whenever applicable.

4. **Link Intake, Snapshot & Challenge Organization (No Live Exploits First):**
   - Whenever the user provides a CTF link, first identify **all** problems/challenges on it (title, category, points, target URL/port, hints, flag format, and full prompt).
   - For each challenge, create `<category>/<challenge_slug>/` containing:
     - `PROBLEM.md`: standardized problem header (`Title`, `Category`, `Points`, `Target`, `Flag Format`, `Description`, `Hints`, `Attachments`).
     - `attachments/`: all downloaded files and extracted archive contents (keep directory structure intact). For web challenges, also save initial static HTML/JS/CSS/headers into `attachments/` without attacking or exploiting the live web target.

5. **Fixed Single-`.txt` Bundle Format (`CHATBOT_BUNDLE.txt` — FORMAT v1) & Handoff:**
   - For every challenge folder, generate `CHATBOT_BUNDLE.txt` using:
     `.\.venv\Scripts\python.exe scripts\pack_challenge_txt.py <category>/<challenge_slug>`
   - After generating `CHATBOT_BUNDLE.txt`, **pause solving and present the bundle paths to the user** so they can upload `CHATBOT_BUNDLE.txt` to Gemini (to generate a shareable chatbot proof link) or instruct you to solve locally.
   - Exact fixed output format (`FORMAT v1`):
     ```text
     ================================================================================
     CTF CHALLENGE BUNDLE (FORMAT v1)
     ================================================================================
     CHALLENGE_NAME: <challenge_slug>
     CATEGORY: <category>
     SOURCE_FOLDER: <path>
     TOTAL_FILES: <count>

     ================================================================================
     [SECTION 1] DEDICATED PROBLEM STATEMENT
     ================================================================================
     <full contents of PROBLEM.md>

     ================================================================================
     [SECTION 2] DIRECTORY & FILE TREE
     ================================================================================
     <challenge_slug>/
       - <relative_path> (<size> bytes)

     ================================================================================
     [SECTION 3] FILES & ATTACHMENTS
     ================================================================================

     --- FILE START: <relative_path> ---
     TYPE: TEXT | BINARY
     SIZE_BYTES: <int>
     SHA256: <hex>
     ENCODING: UTF-8 | BASE64 | METADATA_ONLY
     CONTENT: (for UTF-8 text) | MAGIC_HEX + STRINGS_PREVIEW + CONTENT_BASE64: (for binary <= 512 KB) | MAGIC_HEX + STRINGS_PREVIEW + NOTE (for binary > 512 KB)
     --- FILE END: <relative_path> ---
     ```

6. **Adapting Chatbot Output, Writeups, Shared Repo & Check-Before-Push Policy:**
   - **Check Repo First:** When opening or joining the repository, first read `AI_INSTRUCTIONS.md`, `CHEATSHEET.md`, `.gitignore`, `scripts/`, and existing `<category>/<challenge_slug>/` folders (and check `git status` / `git log` / `git fetch`) to see what the team already created or solved. Never overwrite or duplicate existing teammate work.
   - **Solve & Adapt for GitHub:** When the user pastes Gemini's output/script (or asks you to solve locally), adapt, test, and verify the solution locally in `solve.py`, confirm the exact flag, and write `WRITEUP.md` containing: Problem Summary, How It Was Solved, Tools/Scripts Used, Verified Flag, and Shareable Chatbot Proof Link (if provided). Store reusable tools/utilities in `scripts/`.
   - **Check Properly Before Pushing:** Never commit or push automatically. Before any commit/push:
     1. Run `git fetch` and check `git status -sb` / `git log` against the remote branch to ensure nothing conflicts with teammates' work.
     2. Inspect `git status` and `git diff` to verify only tools (`scripts/`), solve scripts, `PROBLEM.md`, and `WRITEUP.md` are included—never `.venv/`, `CHATBOT_BUNDLE.txt`, raw attachments/binaries, or secrets.
     3. Present the exact files to be pushed and wait for explicit user permission before pushing.
