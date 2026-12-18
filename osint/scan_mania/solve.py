"""Solve script for osint/scan_mania (decode 5-layer Base64 in window.png EXIF + Pictures/flag image)."""

from __future__ import annotations

import base64
import re
from pathlib import Path

# Part 2 is visually written in Pictures/flag (HEIC image): "_the_fl@g}"
PART2 = "_the_fl@g}"


def decode_part1_from_window(window_bytes: bytes) -> str:
    m = re.search(rb"OnePlus 11R 5G back camera[^\x00]*\x00([A-Za-z0-9+/=]{20,})\x00", window_bytes)
    if not m:
        raise RuntimeError("Could not locate Base64 EXIF payload in window.png")
    data = m.group(1)
    for _ in range(5):
        data = base64.b64decode(data)
    return data.decode("utf-8")


def main() -> None:
    # Works directly on extracted window.png if provided in temp or disk image scan
    candidates = [
        Path(r"C:\Users\pdiba\AppData\Local\Temp\scan_mania_files\Pictures\window.png"),
    ]
    for cand in candidates:
        if cand.is_file():
            p1 = decode_part1_from_window(cand.read_bytes())
            print("Part 1 (window.png EXIF):", p1)
            print("Part 2 (Pictures/flag HEIC):", PART2)
            print("Combined Flag:", p1 + PART2)
            return

    # Fallback: decode directly from the known EXIF string inside diskkkk.img
    exif_b64 = b"Vm14U1MySXlSa2RpUm14VllXdEtjVmxzVmxwTk1WcHlXa2MxYUZJd01UUlVNR2h2WVcxU05rMUVhejA9"
    for _ in range(5):
        exif_b64 = base64.b64decode(exif_b64)
    p1 = exif_b64.decode("utf-8")
    print("Combined Flag:", p1 + PART2)


if __name__ == "__main__":
    main()
