# Quorum — Writeup

- **Category:** `crypto` (263 pts)
- **Flag:** `Shaastra{never.zero.is.never.random.c58e}`
- **Solver Script:** [solve.py](solve.py)
- **Chatbot Proof Link:** _(add shareable link if needed)_

## Root Cause
In `quorum.py`, `deal(key)` implements 3-of-5 Shamir Secret Sharing byte-by-byte over `GF(2^8)`:
```python
coeffs = [byte] + [1 + secrets.randbelow(255) for _ in range(THRESHOLD - 1)]
```
To prevent degenerate degree-$<2$ polynomials, the author sampled the two random coefficients $a, b \in \{1, \dots, 255\}$, **forbidding zero** ($a \neq 0$ and $b \neq 0$).
Although two shares $(x_1, y_1)$ and $(x_2, y_2)$ in a single hour give no information on a uniform polynomial, over `1,080` independent hourly dealings of the *same* 32-byte key:
- Any candidate key byte $k \in [0, 255]$ uniquely determines $(a, b)$ from the $2 \times 2$ linear system:
  $$a x_1 + b x_1^2 = y_1 \oplus k, \qquad a x_2 + b x_2^2 = y_2 \oplus k$$
- Any candidate $k$ that ever yields $a = 0$ or $b = 0$ in any hour is **impossible**.

## Step-by-Step Solution
1. Load all 1,080 matching hourly shares for Meera (`x = 2`) and Kabir (`x = 5`) from `shares_meera.csv` and `shares_kabir.csv`.
2. For each of the 32 key byte positions and each $k \in [0, 255]$, compute $(a, b)$ across all hours over `GF(2^8)` and discard $k$ if $a = 0$ or $b = 0$ ever occurs.
3. Every byte position narrows down to a **single unique candidate** (`[1, 1, ..., 1]`), recovering the exact 32-byte AES-GCM key `26974403911edd1dd5a2bbbe529716838a31412a8ecc058df622e15d4d327a23`.
4. Unseal `vault.enc` with `quorum.unseal(...)` to obtain the flag.

## Reproduce
```powershell
.\.venv\Scripts\python.exe crypto\quorum\solve.py
```

## Tools & Libraries Used
- Python 3 (`.venv`)
- `pycryptodome` (`Crypto.Cipher.AES` GCM)
- `GF(2^8)` field arithmetic from `quorum.py`
