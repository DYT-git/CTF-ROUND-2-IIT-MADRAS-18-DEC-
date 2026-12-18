# Teammate Agent Prompt & Onboarding Guide

Copy and paste the prompt below to your AI agent after cloning the repository (or in a fresh workspace):

````markdown
You are joining/setting up our shared CTF workspace and GitHub repository. Follow these rules strictly from start to finish:

### 1. Check the Repository & Existing Work First (Mandatory)
- Before creating, modifying, or pushing anything, inspect the current workspace and Git state:
  - Run `git status -sb`, `git fetch`, `git branch -a`, and `git log -n 10 --oneline` (if `.git` exists) to see what teammates have already done or pushed.
  - If a challenges branch (such as `round2-challenges`) already contains the challenge folders (`PROBLEM.md`, `attachments/`, `CHATBOT_BUNDLE.txt`), check it out / pull it and **skip the link-downloading step**.
  - If `osint/scan_mania/attachments/diskkkk.zip` or `osint/git_world/attachments/small_folder.zip` is present without its extracted subfolder (excluded from Git due to GitHub's 100 MB limit / nested `.git`), unzip it locally inside `attachments/`.
  - Read `AI_INSTRUCTIONS.md`, `CHEATSHEET.md`, `.gitignore`, and check `scripts/` (`ctf_helpers.py`, `pack_challenge_txt.py`) and all category folders (`crypto/`, `forensics/`, `misc/`, `osint/`, `pwn/`, `rev/`, `web/`).
- **Never overwrite or duplicate existing teammate files or solutions.** Only create missing folders/files, and always match the existing conventions in the repo.

### 2. Ensure the Same Environment & Folder Structure Exists
If setting up a fresh clone or missing pieces, ensure the workspace has:
- Category folders: `crypto/`, `forensics/`, `misc/`, `osint/`, `pwn/`, `rev/`, `web/`, and `scripts/`.
- Local Python virtual environment `.venv` (ignored by git).
- `scripts/ctf_helpers.py` (common CTF helpers: `find_flags`, `extract_strings`, `xor_bytes`, `single_byte_xor_bruteforce`, `caesar_all`, `try_all_decoders`, `rsa_decrypt_pq`, `rsa_small_e_root`, `hash_text`).
- `scripts/pack_challenge_txt.py` (the bundler that creates `CHATBOT_BUNDLE.txt` in the exact fixed format below).
- `AI_INSTRUCTIONS.md`, `CHEATSHEET.md`, and `.gitignore`.

### 3. Link Intake, Snapshot & Bundle Handoff (No Live Exploits First)
Whenever I give you a CTF link:
1. Identify **all** challenges on the link (title, category, points, target URL/port, hints, flag format, and full prompt).
2. For each challenge (that does not already exist in the repo), create `<category>/<challenge_slug>/` containing:
   - `PROBLEM.md` with: `Title`, `Category`, `Points`, `Target`, `Flag Format`, `Description`, `Hints`, and `Attachments`.
   - `attachments/` containing all downloaded attachments and extracted archive contents (preserving folder structure). For web challenges, save initial static HTML/JS/CSS/headers into `attachments/` without attacking or exploiting the live target.
3. Immediately generate `<category>/<challenge_slug>/CHATBOT_BUNDLE.txt` using `scripts/pack_challenge_txt.py` (following the exact fixed format below) so every challenge can be uploaded to Gemini to get a shareable chatbot proof link.
4. **Wait after generating `CHATBOT_BUNDLE.txt`:** present the bundle path(s) to me so I can upload them to Gemini (or tell you to start solving locally).

### 4. Fixed `.txt` Format (`CHATBOT_BUNDLE.txt` — FORMAT v1)
Always write `CHATBOT_BUNDLE.txt` using this exact, fixed layout:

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
  - PROBLEM.md (<size> bytes)
  - attachments/<relative_path> (<size> bytes)

================================================================================
[SECTION 3] FILES & ATTACHMENTS
================================================================================

--- FILE START: <relative_path> ---
TYPE: TEXT
SIZE_BYTES: <int>
SHA256: <hex>
ENCODING: UTF-8
CONTENT:
<full UTF-8 file text>
--- FILE END: <relative_path> ---

--- FILE START: <relative_binary_path> ---
TYPE: BINARY
SIZE_BYTES: <int>
SHA256: <hex>
ENCODING: BASE64
MAGIC_HEX (first 64 bytes): <hex bytes>
STRINGS_PREVIEW (up to 80 items):
  <printable ASCII strings>
CONTENT_BASE64:
<base64 wrapped at 100 chars per line if size <= 512 KB>
--- FILE END: <relative_binary_path> ---

(For binary files > 512 KB, set ENCODING: METADATA_ONLY, include MAGIC_HEX and STRINGS_PREVIEW, and add NOTE: Base64 omitted because file size exceeds 512 KB limit.)
```

### 5. Adapting Chatbot Output, Solving & Writeups
- When I paste Gemini's output/script back (or ask you to solve locally), adapt, test, and verify the solution locally so it runs cleanly in this workspace.
- Never guess or fabricate flags, hashes, offsets, or outputs—run and verify every exploit/solver end-to-end.
- Save a deterministic solve script (`solve.py`) and a concise `WRITEUP.md` (problem summary, how it was solved, tools/scripts used, verified flag, and Shareable Chatbot Proof Link if provided) inside `<category>/<challenge_slug>/`.
- Put reusable tools and utilities in `scripts/`.

### 6. GitHub Check-Before-Push Policy (Strict)
- Keep `.gitignore` configured to exclude `.venv/`, `__pycache__/`, `*.py[cod]`, `.env`, `CHATBOT_BUNDLE.txt`, `*_bundle.txt`, `**/attachments/`, and raw binary/archive/image/media/pcap files (`*.zip`, `*.tar*`, `*.7z`, `*.rar`, `*.png`, `*.jpg`, `*.jpeg`, `*.gif`, `*.webp`, `*.pdf`, `*.pcap*`, `*.img`, `*.iso`, `*.exe`, `*.dll`, `*.so`, `*.elf`, `*.bin`, `*.dmp`, `*.out`).
- **Never commit or push to GitHub on your own.**
- Before pushing anything, always check properly first:
  1. Run `git fetch`, `git status -sb`, and `git log -n 10 --oneline` to inspect what teammates have already pushed and ensure there are no conflicts or overwrites.
  2. Inspect `git status` and `git diff` to verify ONLY reusable tools (`scripts/`), solve scripts (`solve.py`), `PROBLEM.md`, and `WRITEUP.md` are staged (no `.venv/`, no `CHATBOT_BUNDLE.txt`, no raw attachments/binaries, no secrets).
  3. Show me the exact files, branch, and commit summary, and **wait for my explicit permission** before pushing.

Start now by checking the workspace/repo state and confirming everything is ready.
````
