#!/usr/bin/env python3
"""data-export-kit step 2: repack a data-export ZIP without sensitive files.

Reads an export archive, writes a NEW zip excluding entries whose names
classify into chosen sensitive categories (same filename categories as
nightly-tool-forge's export-peek), and writes a JSON manifest of what was
kept / removed / skipped. The original archive is never modified. Unsafe
entries (path traversal, absolute paths, symlinks, encrypted entries) are
always skipped, never copied. Entry contents are streamed, not inspected.

Usage:
    python3 repack.py export.zip -o clean.zip
    python3 repack.py export.zip -o clean.zip --exclude "private messages,location"
    python3 repack.py export.zip --dry-run
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import zipfile
from pathlib import Path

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
    ("identity", ["passport", "id_card", "identity", "birth", "ssn", "tax",
                  "profile"]),
    ("search / watch history", ["search_history", "watch_history", "browsing",
                                "browser_history", "my_activity", "history"]),
    ("photos / media", ["photo", "video", "media", "image", "album"]),
]
CATEGORIES = [name for name, _ in SENSITIVE]
DEFAULT_EXCLUDE = [c for c in CATEGORIES if c != "photos / media"]


def classify(name: str) -> list[str]:
    p = name.lower().replace("\\", "/")
    return [cat for cat, needles in SENSITIVE if any(n in p for n in needles)]


def unsafe_reason(info: zipfile.ZipInfo) -> str | None:
    name = info.filename.replace("\\", "/")
    parts = [s for s in name.split("/") if s not in ("", ".")]
    if name.startswith("/") or (len(name) > 1 and name[1] == ":"):
        return "absolute path"
    if ".." in parts:
        return "path traversal (..)"
    if (info.external_attr >> 16) & 0o170000 == 0o120000:
        return "symlink"
    if info.flag_bits & 0x1:
        return "encrypted entry"
    return None


def plan(src: Path, exclude: list[str]) -> dict:
    kept, removed, skipped = [], [], []
    with zipfile.ZipFile(src) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            reason = unsafe_reason(info)
            if reason:
                skipped.append({"name": info.filename, "bytes": info.file_size,
                                "reason": reason})
                continue
            cats = [c for c in classify(info.filename) if c in exclude]
            entry = {"name": info.filename, "bytes": info.file_size,
                     "categories": classify(info.filename)}
            (removed if cats else kept).append(entry)
    return {"kept": kept, "removed": removed, "skipped_unsafe": skipped}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def repack(src: Path, dst: Path, exclude: list[str]) -> dict:
    if src.resolve() == dst.resolve():
        raise ValueError("output must differ from input; original is never modified")
    result = plan(src, exclude)
    kept_names = {e["name"] for e in result["kept"]}
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(
            dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.filename not in kept_names or info.is_dir():
                continue
            # Stream copy; preserve name and timestamp, drop external attrs.
            new = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            new.compress_type = zipfile.ZIP_DEFLATED
            with zin.open(info) as fin, zout.open(new, "w") as fout:
                while True:
                    chunk = fin.read(1 << 20)
                    if not chunk:
                        break
                    fout.write(chunk)
    # Verify: reopen and compare entry set + sizes.
    with zipfile.ZipFile(dst) as zf:
        actual = {i.filename: i.file_size for i in zf.infolist() if not i.is_dir()}
    expected = {e["name"]: e["bytes"] for e in result["kept"]}
    if actual != expected:
        raise RuntimeError("verification failed: output entries differ from plan")
    result["verified"] = True
    result["excluded_categories"] = exclude
    result["kept_bytes"] = sum(expected.values())
    result["removed_bytes"] = sum(e["bytes"] for e in result["removed"])
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Repack a data-export ZIP without sensitive-named files. "
                    "Original untouched; unsafe entries always skipped.",
        epilog="Categories: " + ", ".join(CATEGORIES))
    parser.add_argument("input", help="export .zip")
    parser.add_argument("-o", "--output", help="new .zip to write")
    parser.add_argument("--exclude",
                        help="comma-separated categories to remove "
                             "(default: all except photos / media)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the plan, write nothing")
    parser.add_argument("--manifest",
                        help="manifest JSON path (default: <output>.manifest.json)")
    args = parser.parse_args(argv)

    src = Path(args.input)
    if not src.is_file():
        print(f"error: not found: {src}", file=sys.stderr)
        return 2
    if args.exclude:
        exclude = [c.strip() for c in args.exclude.split(",") if c.strip()]
        unknown = [c for c in exclude if c not in CATEGORIES]
        if unknown:
            print(f"error: unknown categories: {unknown}", file=sys.stderr)
            return 2
    else:
        exclude = DEFAULT_EXCLUDE

    before = sha256(src)
    try:
        if args.dry_run:
            result = plan(src, exclude)
            result["excluded_categories"] = exclude
        else:
            if not args.output:
                print("error: -o/--output is required unless --dry-run",
                      file=sys.stderr)
                return 2
            result = repack(src, Path(args.output), exclude)
    except (ValueError, RuntimeError, zipfile.BadZipFile, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    assert sha256(src) == before, "original archive changed!"

    print(f"kept {len(result['kept'])}, removed {len(result['removed'])}, "
          f"skipped unsafe {len(result['skipped_unsafe'])}")
    for e in result["removed"]:
        print(f"  removed: {e['name']} ({', '.join(e['categories'])})")
    for e in result["skipped_unsafe"]:
        print(f"  skipped: {e['name']} ({e['reason']})")
    if not args.dry_run:
        manifest = Path(args.manifest or (args.output + ".manifest.json"))
        manifest.write_text(json.dumps(result, ensure_ascii=False, indent=2),
                            encoding="utf-8")
        print(f"wrote {args.output} (verified) and {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
