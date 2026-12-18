"""Quick CTF helper utilities for encoding, XOR, classic ciphers, RSA, and flag hunting."""

import base64
import binascii
import codecs
import hashlib
import math
import re
import string
from pathlib import Path


def find_flags(data: bytes | str, prefix: str = r"(?:shaastra|flag|ctf|iit)") -> list[str]:
    """Search bytes or text for common flag patterns (case-insensitive prefix)."""
    text = data.decode("latin-1") if isinstance(data, bytes) else data
    pattern = re.compile(rf"{prefix}[a-z0-9_]*\{{[^}}]+\}}", re.IGNORECASE)
    return pattern.findall(text)


def extract_strings(path: str | Path, min_len: int = 4) -> list[str]:
    """Extract printable ASCII strings from a binary file."""
    raw = Path(path).read_bytes()
    return [m.decode("ascii") for m in re.findall(rb"[\x20-\x7e]{" + str(min_len).encode() + rb",}", raw)]


def xor_bytes(data: bytes, key: bytes) -> bytes:
    """Repeating-key XOR."""
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def single_byte_xor_bruteforce(data: bytes, top_n: int = 5) -> list[tuple[int, int, bytes]]:
    """Return top_n (score, key_byte, plaintext) candidates for single-byte XOR."""
    results = []
    for k in range(256):
        dec = bytes(b ^ k for b in data)
        score = sum(chr(c) in string.ascii_letters + " _{}" for c in dec)
        results.append((score, k, dec))
    results.sort(reverse=True, key=lambda x: x[0])
    return results[:top_n]


def caesar_all(text: str) -> list[tuple[int, str]]:
    """Generate all 26 Caesar shifts."""
    out = []
    for shift in range(26):
        shifted = []
        for ch in text:
            if "a" <= ch <= "z":
                shifted.append(chr((ord(ch) - ord("a") + shift) % 26 + ord("a")))
            elif "A" <= ch <= "Z":
                shifted.append(chr((ord(ch) - ord("A") + shift) % 26 + ord("A")))
            else:
                shifted.append(ch)
        out.append((shift, "".join(shifted)))
    return out


def try_all_decoders(s: str) -> dict[str, str]:
    """Attempt common decodings (base64, base32, hex, rot13, url) on a string."""
    s_clean = s.strip()
    out: dict[str, str] = {}
    out["rot13"] = codecs.decode(s_clean, "rot_13")
    try:
        out["hex"] = bytes.fromhex(s_clean.replace(" ", "")).decode("utf-8", errors="replace")
    except ValueError:
        pass
    for name, fn in [("base64", base64.b64decode), ("base32", base64.b32decode)]:
        try:
            padded = s_clean + "=" * ((4 - len(s_clean) % 4) % 4)
            out[name] = fn(padded).decode("utf-8", errors="replace")
        except (binascii.Error, ValueError):
            pass
    return out


def rsa_decrypt_pq(c: int, p: int, q: int, e: int = 65537) -> bytes:
    """Decrypt RSA ciphertext given primes p, q and public exponent e."""
    n = p * q
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    m = pow(c, d, n)
    length = max(1, (m.bit_length() + 7) // 8)
    return m.to_bytes(length, "big")


def rsa_small_e_root(c: int, e: int = 3) -> bytes | None:
    """Integer e-th root attack when m^e < n."""
    lo, hi = 0, c
    while lo <= hi:
        mid = (lo + hi) // 2
        val = mid**e
        if val == c:
            return mid.to_bytes(max(1, (mid.bit_length() + 7) // 8), "big")
        if val < c:
            lo = mid + 1
        else:
            hi = mid - 1
    return None


def hash_text(text: str) -> dict[str, str]:
    """Compute common hashes of a string."""
    b = text.encode()
    return {
        "md5": hashlib.md5(b).hexdigest(),
        "sha1": hashlib.sha1(b).hexdigest(),
        "sha256": hashlib.sha256(b).hexdigest(),
    }


def egcd(a: int, b: int) -> tuple[int, int, int]:
    """Extended Euclidean algorithm."""
    return math.gcd(a, b), *([0, 0] if a == 0 else [])


if __name__ == "__main__":
    print("CTF helpers loaded. Import functions from scripts.ctf_helpers.")
