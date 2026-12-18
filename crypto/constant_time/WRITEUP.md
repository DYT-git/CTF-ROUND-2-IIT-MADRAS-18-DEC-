# Constant Time — Writeup

- **Category:** `crypto` (192 pts)
- **Flag:** `Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}`
- **Solver Script:** [solve.py](solve.py)
- **Chatbot Proof Link:** _(add shareable link if needed)_

## Root Cause
In `ctaes.py`, the author replaced the standard AES S-box lookup table with:
```python
def sbox(x):
    return x ^ rotl8(x, 1) ^ rotl8(x, 2) ^ rotl8(x, 3) ^ rotl8(x, 4) ^ 0x63
```
By dropping the `GF(2^8)` multiplicative inversion step, the S-box became purely `GF(2)`-affine (`S(a ^ b) = S(a) ^ S(b) ^ 0x63`). Because `ShiftRows`, `MixColumns`, and `AddRoundKey` are also `GF(2)`-affine, all 10 rounds of `ctaes.py` collapse into a single `GF(2)`-affine transformation:
$$E_k(p) = L(p) \oplus c(k)$$
where the $128 \times 128$ binary matrix $L$ does **not depend on the key $k$** at all (`L(p) = E_0(p) ^ E_0(0)`).

## Step-by-Step Solution
1. Construct the $128 \times 128$ binary matrix $L$ by evaluating `encrypt_block(e_i, zero_rk) ^ encrypt_block(0, zero_rk)` for all 128 standard basis vectors $e_i$.
2. Invert $L$ over `GF(2)` using Gaussian elimination to obtain $L^{-1}$.
3. Using the known plaintext/ciphertext block pair `(p0, c0) = (memo.txt[:16], memo.txt.enc[:16])`, recover every 16-byte block $p_i$ of `vault.txt.enc` via:
   $$p_i = p_0 \oplus L^{-1}(c_i \oplus c_0)$$
4. Strip PKCS#7 padding to read the decrypted vault release note and flag.

## Reproduce
```powershell
.\.venv\Scripts\python.exe crypto\constant_time\solve.py
```

## Tools & Libraries Used
- Python 3 (`.venv`)
- Custom `GF(2)` matrix builder & Gaussian elimination in [solve.py](solve.py)
