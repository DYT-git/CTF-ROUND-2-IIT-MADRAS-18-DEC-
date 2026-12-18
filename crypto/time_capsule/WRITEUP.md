# Time Capsule — Writeup

- **Category:** `crypto` (21 pts)
- **Flag:** `Shaastra{time.is.not.a.secret.key.2b9f}`
- **Solver Script:** [solve.py](solve.py)
- **Chatbot Proof Link:** _(add shareable link if needed)_

## Root Cause
In `capsule.py`, the AES-128-CBC encryption key is derived solely from the sealing timestamp in epoch milliseconds:
```python
moment = time.time_ns() // 1_000_000
key = hashlib.sha256(str(moment).encode()).digest()[:16]
```
`note.txt` reveals both the exact minute and timezone: `28 Nov 2026`, `11:47 PM` in Chennai (`IST = UTC+05:30`). That reduces the entire keyspace to 60,000 candidate timestamps (`23:47:00.000`–`23:47:59.999 +05:30`).

## Step-by-Step Solution
1. Slice `capsule.bin` into the 16-byte `iv` (`raw[:16]`) and ciphertext `ct` (`raw[16:]`).
2. Iterate over every millisecond `moment` in `2026-11-28 23:47:00`–`23:47:59 +05:30`.
3. Derive `key = sha256(str(moment).encode()).digest()[:16]`, decrypt with AES-128-CBC, verify PKCS#7 padding, and check for printable ASCII / `Shaastra{`.
4. The exact match occurs at `moment = 1795889870721` (`23:47:50.721 IST`), revealing the message and flag.

## Reproduce
```powershell
.\.venv\Scripts\python.exe crypto\time_capsule\solve.py
```

## Tools & Libraries Used
- Python 3 (`.venv`)
- `pycryptodome` (`Crypto.Cipher.AES`, `Crypto.Util.Padding.unpad`)
- `hashlib`, `datetime`
