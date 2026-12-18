"""Solve script for crypto/quorum (nonzero Shamir coefficients leak key across hours)."""

from __future__ import annotations

import csv
import itertools
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ATT_DIR = HERE / "attachments" / "c3_quorum"
sys.path.insert(0, str(ATT_DIR))

import quorum  # noqa: E402


def load_shares(path: Path) -> tuple[int, dict[int, bytes]]:
    shares: dict[int, bytes] = {}
    x_val = None
    with path.open("r", newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            x_val = int(row["x"])
            shares[int(row["hour"])] = bytes.fromhex(row["share"])
    assert x_val is not None
    return x_val, shares


def main() -> None:
    x1, s1 = load_shares(ATT_DIR / "shares_meera.csv")
    x2, s2 = load_shares(ATT_DIR / "shares_kabir.csv")
    hours = sorted(set(s1) & set(s2))
    key_len = len(s1[hours[0]])

    # Precompute Lagrange-like linear solver for (a, b) from:
    #   a*x1 + b*x1^2 = d1,  a*x2 + b*x2^2 = d2  over GF(2^8)
    x1_sq = quorum.gmul(x1, x1)
    x2_sq = quorum.gmul(x2, x2)
    det = quorum.gmul(x1, x2_sq) ^ quorum.gmul(x2, x1_sq)
    inv_det = quorum.ginv(det)

    # Precompute multiplication tables for speed
    gmul = quorum.gmul
    inv_x2sq = gmul(x2_sq, inv_det)
    inv_x1sq = gmul(x1_sq, inv_det)
    inv_x1 = gmul(x1, inv_det)
    inv_x2 = gmul(x2, inv_det)

    candidates_per_byte: list[list[int]] = []
    for idx in range(key_len):
        obs = [(s1[h][idx], s2[h][idx]) for h in hours]
        valid = []
        for k in range(256):
            ok = True
            for y1, y2 in obs:
                d1 = y1 ^ k
                d2 = y2 ^ k
                a = gmul(d1, inv_x2sq) ^ gmul(d2, inv_x1sq)
                if a == 0:
                    ok = False
                    break
                b = gmul(inv_x1, d2) ^ gmul(inv_x2, d1)
                if b == 0:
                    ok = False
                    break
            if ok:
                valid.append(k)
        candidates_per_byte.append(valid)

    print("Candidates per byte:", [len(c) for c in candidates_per_byte])
    vault_blob = (ATT_DIR / "vault.enc").read_bytes()

    for combo in itertools.product(*candidates_per_byte):
        key = bytes(combo)
        try:
            pt = quorum.unseal(vault_blob, key)
            print("Recovered key:", key.hex())
            print(pt.decode("utf-8", errors="replace"))
            return
        except ValueError:
            continue

    raise RuntimeError("No candidate key unsealed vault.enc")


if __name__ == "__main__":
    main()
