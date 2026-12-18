# Judgment Day — Writeup

- **Category:** `osint` (263 pts)
- **Flag:** `Shaastra{end.of.the.world.secret}`
- **Solver Script:** [solve.py](solve.py)
- **Chatbot Proof Link:** _(add shareable link if needed)_

## Challenge Summary
`resume.pdf` is the CV of fictional candidate **Dave Synthmort** (`github.com/Dave-Synthmort`, `Born 29 Aug 1997`), who lists *"Backend lead for Project TECHCOM (internal, unreleased)"* at Cyberdyne Systems Research.

## Step-by-Step Solution
1. Queried `https://api.github.com/users/Dave-Synthmort/repos` and `/events/public`.
2. Discovered repository `Dave-Synthmort/genesis` (*"Formerly TECHCOM"*), along with a `DeleteEvent` for branch `local-config` tied to closed Pull Request `#1` (`https://github.com/Dave-Synthmort/genesis/pull/1.patch`).
3. Patch `1/3` of PR `#1` (`7932ddbc...`) briefly committed `.env` before it was deleted in patch `2/3`. `.env` contained:
   ```text
   # TECHCOM release key, sealed with genesis.vault.
   # key is the usual (the day it all started).
   TECHCOM_RELEASE_KEY=sealed:1997082902140000d2a6c0de008849eae297b2ef60329a83ba6c300ea10642924b01e9c36f2d7d0376257c897b13a44d203382ae2da68c471d65bdee1e
   ```
4. Read `genesis/vault.py` and `genesis/config.py` (`DAY_ZERO = "1997-08-29T02:14:00"`): `unseal(blob, key)` expects a `DDMMYYYY` date string (`29081997`), derives 64 bytes with `PBKDF2-HMAC-SHA256` (`salt=b"genesis/techcom"`, `200,000` rounds), checks a 16-byte `HMAC-SHA256` tag, and decrypts the SHA-256 counter keystream to reveal `Shaastra{end.of.the.world.secret}`.

## Reproduce
```powershell
.\.venv\Scripts\python.exe osint\judgment_day\solve.py
```

## Tools Used
- GitHub REST API & PR `.patch` inspection
- Python 3 (`.venv`, `hashlib.pbkdf2_hmac`, `hmac`)
