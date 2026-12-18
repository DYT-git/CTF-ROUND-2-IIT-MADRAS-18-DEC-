"""Bundle a CTF challenge folder (problem description + all files) into a fixed-format .txt file for chatbots."""

from __future__ import annotations

import argparse
import base64
import hashlib
import os
import re
from pathlib import Path

TEXT_EXTENSIONS = {
    ".c", ".cc", ".cpp", ".cs", ".css", ".csv", ".env", ".go", ".h", ".hpp",
    ".html", ".ini", ".java", ".js", ".json", ".jsx", ".log", ".md", ".php",
    ".ps1", ".py", ".rb", ".rs", ".sh", ".sql", ".svg", ".toml", ".ts",
    ".tsx", ".txt", ".xml", ".yaml", ".yml",
}

SKIP_DIR_NAMES = {"__pycache__", ".git", ".venv", "node_modules"}
SKIP_FILE_NAMES = {"CHATBOT_BUNDLE.txt"}
SEP = "=" * 80


def is_text_file(path: Path, raw: bytes) -> bool:
    """Heuristically determine whether raw file bytes represent UTF-8/ASCII text."""
    if b"\x00" in raw:
        return False
    if path.suffix.lower() in TEXT_EXTENSIONS:
        try:
            raw.decode("utf-8")
            return True
        except UnicodeDecodeError:
            pass
    if not raw:
        return True
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return False
    control_chars = sum(1 for ch in text if ord(ch) < 32 and ch not in "\n\r\t")
    return (control_chars / len(text)) < 0.02


def build_tree(root: Path, files: list[Path]) -> str:
    """Render a clean relative path listing for all included files."""
    lines = [f"{root.name}/"]
    for file_path in files:
        rel = file_path.relative_to(root).as_posix()
        size = file_path.stat().st_size
        lines.append(f"  - {rel} ({size} bytes)")
    return "\n".join(lines)


def extract_printable_strings(raw: bytes, min_len: int = 4, max_items: int = 80) -> list[str]:
    """Extract top printable ASCII strings from binary data."""
    matches = re.findall(rb"[\x20-\x7e]{" + str(min_len).encode("ascii") + rb",}", raw)
    return [m.decode("ascii", errors="replace") for m in matches[:max_items]]


def format_file_section(root: Path, file_path: Path, max_b64_bytes: int) -> str:
    """Format a single file entry in fixed CHATBOT_BUNDLE v1 syntax."""
    rel = file_path.relative_to(root).as_posix()
    raw = file_path.read_bytes()
    size = len(raw)
    sha256 = hashlib.sha256(raw).hexdigest()

    if is_text_file(file_path, raw):
        text = raw.decode("utf-8", errors="replace").rstrip("\n")
        return "\n".join([
            f"--- FILE START: {rel} ---",
            "TYPE: TEXT",
            f"SIZE_BYTES: {size}",
            f"SHA256: {sha256}",
            "ENCODING: UTF-8",
            "CONTENT:",
            text,
            f"--- FILE END: {rel} ---",
            "",
        ])

    magic_hex = raw[:64].hex(" ")
    strings_preview = extract_printable_strings(raw)

    lines = [
        f"--- FILE START: {rel} ---",
        "TYPE: BINARY",
        f"SIZE_BYTES: {size}",
        f"SHA256: {sha256}",
    ]

    if size <= max_b64_bytes:
        lines.append("ENCODING: BASE64")
        lines.append(f"MAGIC_HEX (first {min(64, size)} bytes): {magic_hex}")
        if strings_preview:
            lines.append(f"STRINGS_PREVIEW (up to {len(strings_preview)} items):")
            lines.extend(f"  {s}" for s in strings_preview)
        b64_raw = base64.b64encode(raw).decode("ascii")
        lines.append("CONTENT_BASE64:")
        lines.extend(b64_raw[i : i + 100] for i in range(0, len(b64_raw), 100))
    else:
        limit_kb = max_b64_bytes // 1024
        lines.append("ENCODING: METADATA_ONLY")
        lines.append(f"MAGIC_HEX (first {min(64, size)} bytes): {magic_hex}")
        if strings_preview:
            lines.append(f"STRINGS_PREVIEW (up to {len(strings_preview)} items):")
            lines.extend(f"  {s}" for s in strings_preview)
        lines.append(
            f"NOTE: Base64 omitted because file size ({size} bytes) exceeds {limit_kb} KB limit."
        )

    lines.append(f"--- FILE END: {rel} ---")
    lines.append("")
    return "\n".join(lines)


def bundle_challenge(
    challenge_dir: Path,
    output_path: Path,
    max_b64_kb: int = 512,
    problem_file: Path | None = None,
) -> Path:
    """Create a fixed-format .txt bundle for all files in challenge_dir."""
    if not challenge_dir.is_dir():
        raise FileNotFoundError(f"Challenge directory not found: {challenge_dir}")

    output_resolved = output_path.resolve()
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(challenge_dir):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIR_NAMES)
        for name in sorted(filenames):
            if name in SKIP_FILE_NAMES or name.endswith("_bundle.txt"):
                continue
            candidate = Path(dirpath) / name
            if candidate.resolve() == output_resolved:
                continue
            files.append(candidate)

    problem_path = problem_file or (challenge_dir / "PROBLEM.md")
    category_name = challenge_dir.parent.name if challenge_dir.parent else "unknown"
    problem_text = (
        problem_path.read_text(encoding="utf-8", errors="replace").strip()
        if problem_path.is_file()
        else "(PROBLEM.md not provided)"
    )

    sections: list[str] = [
        SEP,
        "CTF CHALLENGE BUNDLE (FORMAT v1)",
        SEP,
        f"CHALLENGE_NAME: {challenge_dir.name}",
        f"CATEGORY: {category_name}",
        f"SOURCE_FOLDER: {challenge_dir.as_posix()}",
        f"TOTAL_FILES: {len(files)}",
        "",
        SEP,
        "[SECTION 1] DEDICATED PROBLEM STATEMENT",
        SEP,
        problem_text,
        "",
        SEP,
        "[SECTION 2] DIRECTORY & FILE TREE",
        SEP,
        build_tree(challenge_dir, files),
        "",
        SEP,
        "[SECTION 3] FILES & ATTACHMENTS",
        SEP,
        "",
    ]

    max_b64_bytes = max_b64_kb * 1024
    for file_path in files:
        if problem_path.is_file() and file_path.resolve() == problem_path.resolve():
            continue
        sections.append(format_file_section(challenge_dir, file_path, max_b64_bytes))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(sections), encoding="utf-8")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Pack a CTF challenge folder into a fixed-format .txt file for chatbots."
    )
    parser.add_argument("challenge_dir", type=Path, help="Path to the challenge directory")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output .txt path (default: <challenge_dir>/CHATBOT_BUNDLE.txt)",
    )
    parser.add_argument(
        "--max-b64-kb",
        type=int,
        default=512,
        help="Maximum binary file size in KB to inline as Base64 (default: 512)",
    )
    parser.add_argument(
        "--problem-file",
        type=Path,
        default=None,
        help="Optional explicit path to problem description file (default: PROBLEM.md)",
    )
    args = parser.parse_args()

    out = args.output or (args.challenge_dir / "CHATBOT_BUNDLE.txt")
    written = bundle_challenge(
        args.challenge_dir,
        out,
        max_b64_kb=args.max_b64_kb,
        problem_file=args.problem_file,
    )
    print(f"Wrote chatbot bundle: {written} ({written.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
