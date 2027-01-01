#!/usr/bin/env python3
"""agent-context-pack step 1: pack task files into one Markdown context file.

Collects the files you name (files or directories), applies ignore rules
(.git, node_modules, caches, binaries, oversized files), truncates long
files with an explicit note, and writes a single Markdown pack with a
file tree first. Local only, zero dependencies.

Redaction is step 2 and is NOT done here yet: the pack header says so,
and --warn-secrets counts secret-like patterns without printing values
so you know whether to wait for step 2 or redact by hand.

Examples:
  python3 pack.py src/ notes.md -o context.md
  python3 pack.py . --max-file-kb 64 --max-total-kb 512 -o context.md
  python3 pack.py error.log --title "Bug: login fails" -o context.md
"""

from __future__ import annotations

import argparse
import fnmatch
import re
import sys
from pathlib import Path

IGNORE_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv",
               "dist", "build", ".next", "target", ".cache"}
IGNORE_GLOBS = ["*.pyc", "*.png", "*.jpg", "*.jpeg", "*.gif", "*.webp",
                "*.pdf", "*.zip", "*.tar", "*.gz", "*.mp4", "*.mov",
                "*.mp3", "*.woff", "*.woff2", "*.ico", "*.lock"]
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})\b"),
    re.compile(r"\b(?:password|passwd|secret|token|api[_-]?key)\s*[:=]\s*[^\s,;\"']{4,}", re.I),
]


def collect(paths: list[Path], extra_ignores: list[str]) -> tuple[list[Path], list[str]]:
    files, skipped = [], []
    for base in paths:
        if base.is_file():
            files.append(base)
            continue
        for p in sorted(base.rglob("*")):
            rel_parts = set(p.relative_to(base).parts)
            if rel_parts & IGNORE_DIRS:
                continue
            if not p.is_file() or p.is_symlink():
                continue
            if any(fnmatch.fnmatch(p.name, g) for g in IGNORE_GLOBS + extra_ignores):
                skipped.append(str(p))
                continue
            files.append(p)
    # Dedupe, keep order.
    seen, out = set(), []
    for f in files:
        key = str(f.resolve())
        if key not in seen:
            seen.add(key)
            out.append(f)
    return out, skipped


def read_text(path: Path, max_bytes: int) -> tuple[str, bool, bool]:
    """Returns (text, truncated, binary)."""
    data = path.read_bytes()
    if b"\0" in data[:8192]:
        return "", False, True
    truncated = len(data) > max_bytes
    text = data[:max_bytes].decode("utf-8", errors="replace")
    return text, truncated, False


def count_secrets(text: str) -> int:
    return sum(len(p.findall(text)) for p in SECRET_PATTERNS)


def build_pack(files: list[Path], title: str, max_file: int, max_total: int,
               warn_secrets: bool) -> tuple[str, dict]:
    lines = [f"# Context pack: {title}", "",
             "Generated locally by agent-context-pack. "
             "Not redacted yet (redaction is step 2) — check before sharing.", ""]
    stats = {"files": 0, "truncated": 0, "binary_skipped": 0,
             "total_bytes": 0, "secret_like": 0, "omitted_over_budget": 0}
    entries = []
    budget = max_total
    for f in files:
        size = f.stat().st_size
        text, truncated, binary = read_text(f, max_file)
        if binary:
            stats["binary_skipped"] += 1
            continue
        if len(text.encode()) > budget and stats["files"] > 0:
            stats["omitted_over_budget"] += 1
            continue
        budget -= len(text.encode())
        stats["files"] += 1
        stats["total_bytes"] += len(text.encode())
        if truncated:
            stats["truncated"] += 1
        if warn_secrets:
            stats["secret_like"] += count_secrets(text)
        entries.append((f, size, text, truncated))
    lines.append("## Files")
    lines.append("")
    for f, size, _t, truncated in entries:
        note = " (truncated)" if truncated else ""
        lines.append(f"- `{f}` ({size} bytes){note}")
    if stats["omitted_over_budget"]:
        lines.append(f"- ... {stats['omitted_over_budget']} file(s) omitted: total budget reached")
    if stats["binary_skipped"]:
        lines.append(f"- ... {stats['binary_skipped']} binary file(s) skipped")
    lines.append("")
    for f, size, text, truncated in entries:
        lines.append(f"## `{f}`")
        lines.append("")
        fence = "````" if "```" in text else "```"
        lines.append(fence)
        lines.append(text.rstrip("\n"))
        lines.append(fence)
        if truncated:
            lines.append(f"\n[Truncated at {max_file} bytes; original {size} bytes.]")
        lines.append("")
    return "\n".join(lines), stats


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Pack task files into one Markdown context file (local, zero dependencies).",
        epilog="Example: python3 pack.py src/ notes.md -o context.md")
    parser.add_argument("paths", nargs="+", help="files or directories to pack")
    parser.add_argument("-o", "--output", help="output file (default: stdout)")
    parser.add_argument("--title", default="task", help="pack title")
    parser.add_argument("--max-file-kb", type=int, default=64)
    parser.add_argument("--max-total-kb", type=int, default=512)
    parser.add_argument("--ignore", action="append", default=[],
                        help="extra filename glob to ignore (repeatable)")
    parser.add_argument("--warn-secrets", action="store_true",
                        help="count secret-like patterns (values never printed)")
    args = parser.parse_args(argv)
    bases = [Path(p).expanduser() for p in args.paths]
    for b in bases:
        if not b.exists():
            print(f"error: path not found: {b}", file=sys.stderr)
            return 2
    files, skipped = collect(bases, args.ignore)
    if not files:
        print("error: no packable files found", file=sys.stderr)
        return 2
    pack, stats = build_pack(files, args.title, args.max_file_kb * 1024,
                             args.max_total_kb * 1024, args.warn_secrets)
    if args.output:
        Path(args.output).write_text(pack, encoding="utf-8")
    else:
        print(pack)
    print(f"packed {stats['files']} file(s), {stats['total_bytes']} bytes, "
          f"{stats['truncated']} truncated, {stats['binary_skipped']} binary skipped, "
          f"{len(skipped)} ignored by name, {stats['omitted_over_budget']} over budget",
          file=sys.stderr)
    if args.warn_secrets:
        print(f"secret-like patterns: {stats['secret_like']} "
              "(counts only; redact before sharing)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
