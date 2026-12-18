# Scan Mania — Writeup

- **Category:** `osint` (200 pts)
- **Flag:** `Shaastra{Th!s_1s_the_fl@g}`
- **Solver Script:** [solve.py](solve.py)
- **Chatbot Proof Link:** _(add shareable link if needed)_

## Challenge Summary
`diskkkk.zip` unpacks to a 100 MB raw disk image (`diskkkk.img`).

## Step-by-Step Solution
1. Parsed the MBR partition table of `diskkkk.img`: Partition 1 (`0x83`, Linux ext filesystem) starts at LBA `2048` (`1,048,576` bytes offset, `202,752` sectors).
2. Sliced Partition 1 and listed its directories via WSL `debugfs` (`Desktop/`, `Documents/`, `Music/`, `Pictures/`).
3. Inspected `Pictures/`:
   - `window.png` (`4,494,266` bytes) is actually an `image/heic` photo taken on a `OnePlus 11R 5G`. Its EXIF tail after `OnePlus 11R 5G back camera 5.59mm f/1.8` holds a 5-layer Base64 string:
     `Vm14U1MySXlSa2RpUm14VllXdEtjVmxzVmxwTk1WcHlXa2MxYUZJd01UUlVNR2h2WVcxU05rMUVhejA9`
     Decoding Base64 five times yields `Shaastra{Th!s_1s`.
   - `flag` (`746,710` bytes) is also an `image/heic` photo showing handwritten text: `_the_fl@g}`.
4. Combining both halves gives `Shaastra{Th!s_1s_the_fl@g}`.

## Reproduce
```powershell
.\.venv\Scripts\python.exe osint\scan_mania\solve.py
```

## Tools Used
- Python 3 (`.venv`, `base64`, MBR parsing)
- WSL `/sbin/debugfs` (`ls -l`, `rdump`)
- HEIC image inspection
