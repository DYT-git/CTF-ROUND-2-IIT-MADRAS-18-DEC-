"""Solve script for osint/judgment_day (unseal TECHCOM_RELEASE_KEY from Dave-Synthmort/genesis PR #1)."""

from __future__ import annotations

import hashlib
import hmac

SALT = b"genesis/techcom"
ROUNDS = 200_000
SEALED_BLOB = (
    "sealed:1997082902140000d2a6c0de008849eae297b2ef60329a83ba6c300ea1064292"
    "4b01e9c36f2d7d0376257c897b13a44d203382ae2da68c471d65bdee1e"
)
DAY_ZERO_KEY = "29081997"  # DDMMYYYY from resume DOB (29 Aug 1997) & genesis/config.py DAY_ZERO


def unseal(blob: str, key: str) -> str:
    raw = bytes.fromhex(blob.removeprefix("sealed:"))
    nonce, ct, tag = raw[:12], raw[12:-16], raw[-16:]
    k = hashlib.pbkdf2_hmac("sha256", key.encode(), SALT, ROUNDS, dklen=64)
    enc, mac = k[:32], k[32:]
    if not hmac.compare_digest(tag, hmac.new(mac, nonce + ct, "sha256").digest()[:16]):
        raise ValueError("bad key")
    keystream = b""
    ctr = 0
    while len(keystream) < len(ct):
        keystream += hashlib.sha256(enc + nonce + ctr.to_bytes(4, "big")).digest()
        ctr += 1
    return bytes(a ^ b for a, b in zip(ct, keystream[: len(ct)])).decode("utf-8")


def main() -> None:
    print(unseal(SEALED_BLOB, DAY_ZERO_KEY))


if __name__ == "__main__":
    main()
