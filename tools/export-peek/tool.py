#!/usr/bin/env python3
"""export-peek: inventory a data-export ZIP (or extracted folder) locally.

Reads only entry names, sizes and timestamps from the ZIP central directory
(or a directory listing). It never extracts, never opens file contents, and
never prints contents. It flags files whose *names* suggest private data
(messages, IP logs, location, credentials, payments...) and archive-safety
problems (path traversal, symlinks, duplicates, encrypted entries, extreme
compression ratios), so you know what you are holding before you upload the
export to some viewer site, share it, or extract it.

Usage:
    python3 tool.py export.zip
    python3 tool.py part1.zip part2.zip --json
    python3 tool.py --check export.zip      # exit 1 if sensitive/unsafe found
    python3 tool.py --totals-only export.zip  # hide every file name
    python3 tool.py extracted-folder/

Exit codes: 0 = ok, 1 = --check found sensitive or unsafe entries,
2 = input could not be read.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

# Name-based sensitivity categories. Matching is on the lowercased path with
# separators normalized; these are hints from file names, not content scans.
SENSITIVE = [
    ("private messages", ["message", "chat_history", "chats", "direct_message",
                          "inbox", "mail", "mbox", "conversation"]),
    ("ip / login logs", ["ip_log", "ip_logs", "login", "session", "device",
                         "security_log", "access_log", "auth_log"]),
    ("location", ["location", "gps", "geo", "places", "timeline",
                  "location_history"]),
    ("contacts", ["contact", "address_book", "friends", "followers",
                  "following", "subscribers"]),
    ("credentials", ["password", "credential", "token", "cookie", "secret",
                     "api_key", "apikey", ".env", "keychain", "vault"]),
    ("payments", ["payment", "billing", "invoice", "order", "purchase",
                  "receipt", "transaction", "card"]),
    ("health", ["health", "medical", "fitness", "heart_rate", "sleep"]),
    ("identity", ["passport", "id_card", "identity", "birth", "ssn",
                  "tax", "profile"]),
    ("search / watch history", ["search_history", "watch_history",
                                "browsing", "browser_history", "my_activity",
                                "history"]),
    ("photos / media", ["photo", "video", "media", "image", "album"]),
]

EXECUTABLE_EXTS = {".exe", ".dll", ".so", ".dylib", ".sh", ".bat", ".cmd",
                   ".ps1", ".msi", ".dmg", ".pkg", ".app", ".scr", ".com",
                   ".jar", ".apk"}
ARCHIVE_EXTS = {".zip", ".tar", ".gz", ".tgz", ".7z", ".rar", ".bz2", ".xz"}
RATIO_WARN = 100          # uncompressed/compressed above this is suspicious
RATIO_MIN_SIZE = 10 * 1024 * 1024  # ...only when the entry is also large


def human(n: int) -> str:
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(n) < 1024 or unit == "TiB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n} B"


def classify(path: str) -> list[str]:
    p = path.lower().replace("\\", "/")
    hits = []
    for label, needles in SENSITIVE:
        if any(needle in p for needle in needles):
            hits.append(label)
    return hits


def entry_flags(name: str, is_symlink: bool, encrypted: bool,
                size: int, compressed: int) -> list[str]:
    flags = []
    norm = name.replace("\\", "/")
    parts = [seg for seg in norm.split("/") if seg not in ("", ".")]
    if norm.startswith("/") or re.match(r"^[A-Za-z]:", norm):
        flags.append("absolute path")
    if ".." in parts:
        flags.append("path traversal (..)")
    if is_symlink:
        flags.append("symlink")
    if encrypted:
        flags.append("encrypted entry")
    ext = Path(norm).suffix.lower()
    if ext in EXECUTABLE_EXTS:
        flags.append("executable file")
    if ext in ARCHIVE_EXTS and not norm.endswith("/"):
        flags.append("nested archive")
    if (size >= RATIO_MIN_SIZE and compressed > 0
            and size / compressed > RATIO_WARN):
        flags.append(f"extreme compression ratio {size // compressed}:1")
    return flags


def collect_zip(path: Path) -> list[dict]:
    entries = []
    with zipfile.ZipFile(path) as zf:
        for info in zf.infolist():
            mode = (info.external_attr >> 16) & 0xFFFF
            is_link = stat.S_ISLNK(mode) if mode else False
            entries.append({
                "name": info.filename,
                "size": info.file_size,
                "compressed": info.compress_size,
                "is_dir": info.is_dir(),
                "date": "%04d-%02d-%02d" % info.date_time[:3],
                "flags": entry_flags(info.filename, is_link,
                                     bool(info.flag_bits & 0x1),
                                     info.file_size, info.compress_size),
            })
    return entries


def collect_dir(path: Path) -> list[dict]:
    entries = []
    for root, dirs, files in os.walk(path, followlinks=False):
        for name in dirs + files:
            full = Path(root) / name
            rel = full.relative_to(path).as_posix()
            is_link = full.is_symlink()
            try:
                st = full.lstat()
                size = 0 if (full.is_dir() and not is_link) else st.st_size
            except OSError:
                size = 0
            import datetime
            date = datetime.date.fromtimestamp(st.st_mtime).isoformat() \
                if 'st' in locals() else ""
            entries.append({
                "name": rel + ("/" if full.is_dir() and not is_link else ""),
                "size": size,
                "compressed": size,
                "is_dir": full.is_dir() and not is_link,
                "date": date,
                "flags": entry_flags(rel, is_link, False, size, size),
            })
    return entries


def summarize(entries: list[dict]) -> dict:
    files = [e for e in entries if not e["is_dir"]]
    by_top: dict[str, dict] = defaultdict(lambda: {"files": 0, "bytes": 0})
    by_ext: Counter = Counter()
    ext_bytes: Counter = Counter()
    sensitive: dict[str, list[str]] = defaultdict(list)
    flagged: list[dict] = []
    names = Counter()
    lower_names = Counter()
    for e in files:
        top = e["name"].replace("\\", "/").split("/")[0] or "(root)"
        by_top[top]["files"] += 1
        by_top[top]["bytes"] += e["size"]
        ext = Path(e["name"]).suffix.lower() or "(none)"
        by_ext[ext] += 1
        ext_bytes[ext] += e["size"]
        for label in classify(e["name"]):
            sensitive[label].append(e["name"])
        if e["flags"]:
            flagged.append({"name": e["name"], "flags": e["flags"]})
        names[e["name"]] += 1
        lower_names[e["name"].lower()] += 1
    duplicates = sorted(n for n, c in names.items() if c > 1)
    case_collisions = sorted(
        n for n, c in lower_names.items()
        if c > 1 and n not in [d.lower() for d in duplicates])
    dates = sorted(e["date"] for e in files if e["date"])
    largest = sorted(files, key=lambda e: -e["size"])[:10]
    return {
        "files": len(files),
        "directories": len(entries) - len(files),
        "uncompressed_bytes": sum(e["size"] for e in files),
        "compressed_bytes": sum(e["compressed"] for e in files),
        "date_range": [dates[0], dates[-1]] if dates else None,
        "by_top_folder": dict(sorted(by_top.items(),
                                     key=lambda kv: -kv[1]["bytes"])),
        "by_extension": {ext: {"files": by_ext[ext],
                               "bytes": ext_bytes[ext]}
                         for ext in sorted(by_ext,
                                           key=lambda x: -ext_bytes[x])},
        "sensitive_categories": {k: sorted(v)
                                 for k, v in sorted(sensitive.items())},
        "flagged_entries": flagged,
        "duplicate_names": duplicates,
        "case_collisions": case_collisions,
        "largest_files": [{"name": e["name"], "bytes": e["size"]}
                          for e in largest],
    }


def has_findings(summary: dict) -> bool:
    return bool(summary["sensitive_categories"] or summary["flagged_entries"]
                or summary["duplicate_names"] or summary["case_collisions"])


def print_report(source: str, s: dict, totals_only: bool) -> None:
    print(f"{source}: {s['files']} file(s), "
          f"{human(s['uncompressed_bytes'])} uncompressed, "
          f"{human(s['compressed_bytes'])} compressed")
    if s["date_range"]:
        print(f"  entry dates: {s['date_range'][0]} .. {s['date_range'][1]}")
    print("  by top folder:")
    for top, v in list(s["by_top_folder"].items())[:15]:
        label = "(hidden)" if totals_only else top
        print(f"    {label}: {v['files']} file(s), {human(v['bytes'])}")
    print("  by extension: " + ", ".join(
        f"{ext} x{v['files']} ({human(v['bytes'])})"
        for ext, v in list(s["by_extension"].items())[:12]))
    if s["sensitive_categories"]:
        print("  sensitive-looking files (by name only, contents not read):")
        for label, names in s["sensitive_categories"].items():
            print(f"    {label}: {len(names)} file(s)")
            if not totals_only:
                for n in names[:10]:
                    print(f"      {n}")
                if len(names) > 10:
                    print(f"      ... and {len(names) - 10} more")
    else:
        print("  sensitive-looking files: none by name")
    if s["flagged_entries"]:
        print("  archive-safety flags:")
        for f in s["flagged_entries"][:20]:
            name = "(hidden)" if totals_only else f["name"]
            print(f"    {name}: {', '.join(f['flags'])}")
    if s["duplicate_names"]:
        print(f"  duplicate entry names: {len(s['duplicate_names'])}")
        if not totals_only:
            for n in s["duplicate_names"][:10]:
                print(f"    {n}")
    if s["case_collisions"]:
        print(f"  case-insensitive name collisions: "
              f"{len(s['case_collisions'])} (breaks on Windows/macOS)")
    if not totals_only and s["largest_files"]:
        print("  largest files:")
        for f in s["largest_files"][:5]:
            print(f"    {human(f['bytes']):>10}  {f['name']}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Inventory a data-export ZIP or folder locally: sizes, "
                    "folders, extensions, sensitive-looking file names and "
                    "archive-safety flags. Never extracts or reads contents.",
        epilog="Examples: python3 tool.py export.zip | "
               "python3 tool.py --check --totals-only export.zip")
    parser.add_argument("paths", nargs="+",
                        help=".zip files and/or extracted folders")
    parser.add_argument("--check", action="store_true",
                        help="exit 1 if sensitive or unsafe entries found")
    parser.add_argument("--totals-only", action="store_true",
                        help="hide every file/folder name in the report")
    parser.add_argument("--json", action="store_true",
                        help="machine-readable JSON report")
    args = parser.parse_args(argv)

    reports = []
    errors = 0
    for raw in args.paths:
        path = Path(raw)
        try:
            if path.is_dir():
                entries = collect_dir(path)
            elif path.is_file():
                entries = collect_zip(path)
            else:
                raise FileNotFoundError(raw)
        except (OSError, zipfile.BadZipFile) as exc:
            print(f"error: cannot read {raw}: {exc}", file=sys.stderr)
            errors += 1
            continue
        reports.append((raw, summarize(entries)))

    if args.json:
        out = []
        for source, s in reports:
            if args.totals_only:
                s = {**s,
                     "by_top_folder": {},
                     "sensitive_categories": {
                         k: len(v) for k, v in
                         s["sensitive_categories"].items()},
                     "flagged_entries": [
                         {"flags": f["flags"]}
                         for f in s["flagged_entries"]],
                     "duplicate_names": len(s["duplicate_names"]),
                     "case_collisions": len(s["case_collisions"]),
                     "largest_files": []}
            out.append({"source": source, **s})
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        for source, s in reports:
            print_report(source, s, args.totals_only)

    if errors:
        return 2
    if args.check and any(has_findings(s) for _, s in reports):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
