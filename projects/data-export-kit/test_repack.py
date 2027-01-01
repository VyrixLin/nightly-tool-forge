#!/usr/bin/env python3
"""Tests for data-export-kit repack. Fictional archives only."""

import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import repack  # noqa: E402


def make_zip(path: Path) -> None:
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("conversations.json", "{}")
        zf.writestr("messages/inbox/demo/message_1.json", "{}")
        zf.writestr("security/ip_logs.json", "[]")
        zf.writestr("location/timeline.json", "[]")
        zf.writestr("photos/album/demo.jpg", "fake-jpeg")
        zf.writestr("readme.txt", "hi")
        zf.writestr("../escape.txt", "nope")
        link = zipfile.ZipInfo("link.txt")
        link.external_attr = 0o120777 << 16
        zf.writestr(link, "readme.txt")


def main() -> int:
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("ok  " if cond else "FAIL") + " " + name)

    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "export.zip"
        dst = Path(tmp) / "clean.zip"
        make_zip(src)
        before = hashlib.sha256(src.read_bytes()).hexdigest()

        result = repack.repack(src, dst, repack.DEFAULT_EXCLUDE)
        kept = {e["name"] for e in result["kept"]}
        removed = {e["name"] for e in result["removed"]}
        check("chat export kept by default? conversations is private",
              "conversations.json" in removed)
        check("inbox removed", "messages/inbox/demo/message_1.json" in removed)
        check("ip logs removed", "security/ip_logs.json" in removed)
        check("location removed", "location/timeline.json" in removed)
        check("photos kept by default", "photos/album/demo.jpg" in kept)
        check("readme kept", "readme.txt" in kept)
        check("traversal skipped", any(
            e["name"] == "../escape.txt" for e in result["skipped_unsafe"]))
        check("symlink skipped", any(
            e["name"] == "link.txt" for e in result["skipped_unsafe"]))
        check("verified flag", result["verified"] is True)
        with zipfile.ZipFile(dst) as zf:
            names = set(zf.namelist())
            check("output contents match kept", names == kept)
            check("kept content intact", zf.read("readme.txt") == b"hi")
        check("original unchanged",
              hashlib.sha256(src.read_bytes()).hexdigest() == before)

        only_loc = repack.plan(src, ["location"])
        check("custom exclude keeps inbox", any(
            e["name"].startswith("messages/") for e in only_loc["kept"]))

        out = subprocess.run(
            [sys.executable, str(HERE / "repack.py"), str(src),
             "-o", str(Path(tmp) / "c2.zip")],
            text=True, capture_output=True)
        check("cli exit 0", out.returncode == 0)
        manifest = Path(str(Path(tmp) / "c2.zip") + ".manifest.json")
        check("manifest written", manifest.is_file()
              and json.loads(manifest.read_text())["verified"] is True)
        out = subprocess.run(
            [sys.executable, str(HERE / "repack.py"), str(src), "--dry-run"],
            text=True, capture_output=True)
        check("dry run", out.returncode == 0 and "removed" in out.stdout)
        out = subprocess.run(
            [sys.executable, str(HERE / "repack.py"), str(src),
             "-o", str(src)], text=True, capture_output=True)
        check("refuses overwrite original", out.returncode == 2)
        out = subprocess.run(
            [sys.executable, str(HERE / "repack.py"), str(src),
             "--exclude", "nope", "--dry-run"], text=True, capture_output=True)
        check("unknown category exit 2", out.returncode == 2)

    failed = [n for n, ok in checks if not ok]
    print(f"{len(checks) - len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
