"""Solve script for osint/git_world (extract flag parts across git history and branches)."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE / "attachments" / "small_folder" / "gitquestion"


def main() -> None:
    log_all = subprocess.check_output(
        ["git", "-C", str(REPO), "log", "--all", "-p"],
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    part1 = re.search(r"Here is the flag for you:\s*(Shaastra\{\S+)", log_all)
    part2 = re.search(r"Author:\s*(\S+)\s*<", log_all)
    # Specifically from the fourth commit ("This Commit helps you find 2nd part of flag")
    fourth_block = subprocess.check_output(
        ["git", "-C", str(REPO), "show", "5f1fc3655e07e2844f63f34623cec417301bc118"],
        text=True,
        encoding="utf-8",
    )
    author_m = re.search(r"Author:\s*(\S+)\s*<", fourth_block)
    part3 = re.search(r"And here is the last part:\s*(\S+\})", log_all)

    assert part1 and author_m and part3, "Could not find all 3 flag parts"
    flag = f"{part1.group(1)}{author_m.group(1)}{part3.group(1)}"
    print("Flag:", flag)


if __name__ == "__main__":
    main()
