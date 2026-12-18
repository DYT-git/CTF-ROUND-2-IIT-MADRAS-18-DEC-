"""Solve script for crypto/constant_time (GF(2)-affine AES without SubBytes inversion)."""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ATT_DIR = HERE / "attachments" / "c2_constant_time"
sys.path.insert(0, str(ATT_DIR))

import ctaes  # noqa: E402


def bytes_to_bits(b: bytes) -> list[int]:
    return [(b[i // 8] >> (7 - (i % 8))) & 1 for i in range(128)]


def bits_to_bytes(bits: list[int]) -> bytes:
    out = bytearray(16)
    for i, bit in enumerate(bits):
        if bit:
            out[i // 8] |= 1 << (7 - (i % 8))
    return bytes(out)


def build_linear_matrix() -> list[list[int]]:
    """Build 128x128 GF(2) matrix L where E_k(p) ^ E_k(0) = L * p (independent of key)."""
    zero_rk = ctaes.expand_key(b"\x00" * 16)
    base = ctaes.encrypt_block(b"\x00" * 16, zero_rk)
    cols = []
    for i in range(128):
        vec = bytearray(16)
        vec[i // 8] |= 1 << (7 - (i % 8))
        out = bytes(a ^ b for a, b in zip(ctaes.encrypt_block(bytes(vec), zero_rk), base))
        cols.append(bytes_to_bits(out))
    # Transpose cols -> rows (128x128)
    return [[cols[c][r] for c in range(128)] for r in range(128)]


def invert_gf2_matrix(mat: list[list[int]]) -> list[list[int]]:
    n = len(mat)
    aug = [row[:] + [1 if i == j else 0 for j in range(n)] for i, row in enumerate(mat)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if aug[r][col]), None)
        if pivot is None:
            raise ValueError("Matrix is singular over GF(2)")
        aug[col], aug[pivot] = aug[pivot], aug[col]
        for r in range(n):
            if r != col and aug[r][col]:
                aug[r] = [a ^ b for a, b in zip(aug[r], aug[col])]
    return [row[n:] for row in aug]


def apply_gf2(mat: list[list[int]], vec: bytes) -> bytes:
    bits = bytes_to_bits(vec)
    out = [sum(row[j] & bits[j] for j in range(128)) & 1 for row in mat]
    return bits_to_bytes(out)


def main() -> None:
    memo_pt = (ATT_DIR / "memo.txt").read_bytes()
    memo_ct = (ATT_DIR / "memo.txt.enc").read_bytes()
    vault_ct = (ATT_DIR / "vault.txt.enc").read_bytes()

    p0 = memo_pt[:16]
    c0 = memo_ct[:16]

    L = build_linear_matrix()
    L_inv = invert_gf2_matrix(L)

    pt_blocks = []
    for i in range(0, len(vault_ct), 16):
        ci = vault_ct[i : i + 16]
        diff_c = bytes(a ^ b for a, b in zip(ci, c0))
        diff_p = apply_gf2(L_inv, diff_c)
        pt_blocks.append(bytes(a ^ b for a, b in zip(p0, diff_p)))

    raw_pt = b"".join(pt_blocks)
    pad_len = raw_pt[-1]
    if 1 <= pad_len <= 16 and raw_pt.endswith(bytes([pad_len]) * pad_len):
        raw_pt = raw_pt[:-pad_len]
    print(raw_pt.decode("utf-8", errors="replace"))


if __name__ == "__main__":
    main()
