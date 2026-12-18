"""Solve script for crypto/time_capsule."""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone
from pathlib import Path

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

HERE = Path(__file__).resolve().parent
CAPSULE_PATH = HERE / "attachments" / "c1_time_capsule" / "capsule.bin"


def try_window(start_dt: datetime, minutes: int, iv: bytes, ct: bytes) -> tuple[int, str] | None:
    start_ms = int(start_dt.timestamp() * 1000)
    total_ms = minutes * 60 * 1000
    for offset in range(total_ms):
        moment = start_ms + offset
        key = hashlib.sha256(str(moment).encode()).digest()[:16]
        dec = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
        # Fast check on PKCS#7 last byte before full unpad
        pad_len = dec[-1]
        if 1 <= pad_len <= 16:
            try:
                pt = unpad(dec, 16)
            except ValueError:
                continue
            if b"Shaastra{" in pt or all(32 <= b < 127 or b in (9, 10, 13) for b in pt):
                return moment, pt.decode("utf-8", errors="replace")
    return None


def main() -> None:
    raw = CAPSULE_PATH.read_bytes()
    iv, ct = raw[:16], raw[16:]

    ist = timezone(timedelta(hours=5, minutes=30))
    # Note says: 28 Nov 2026, 11:47 PM in Chennai (IST = UTC+05:30)
    candidates = [
        ("23:47 IST", datetime(2026, 11, 28, 23, 47, 0, tzinfo=ist), 1),
        ("23:46-23:48 IST", datetime(2026, 11, 28, 23, 46, 0, tzinfo=ist), 3),
        ("23:47 UTC", datetime(2026, 11, 28, 23, 47, 0, tzinfo=timezone.utc), 1),
    ]

    for label, start_dt, mins in candidates:
        res = try_window(start_dt, mins, iv, ct)
        if res is not None:
            moment, pt = res
            print(f"[{label}] moment={moment}")
            print(pt)
            return

    raise RuntimeError("Failed to find valid sealing millisecond in expected windows.")


if __name__ == "__main__":
    main()
