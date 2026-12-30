#!/usr/bin/env python3
"""Tests for export-peek. Run: python3 test.py (exit 0 = all pass)."""

import json
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

TOOL = Path(__file__).with_name("tool.py")
passed = 0


def check(label, condition):
    global passed
    assert condition, label
    passed += 1
    print(f"ok {passed}: {label}")


def make_zip(path, entries):
    """entries: {name: bytes} or {name: (bytes, external_attr)}."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, value in entries.items():
            if isinstance(value, tuple):
                data, attr = value
                info = zipfile.ZipInfo(name)
                info.external_attr = attr
                zf.writestr(info, data)
            else:
                zf.writestr(name, value)


def run(*args):
    result = subprocess.run([sys.executable, str(TOOL), *args],
                            capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)

    # 1. A typical platform export: sensitive names flagged, contents hidden.
    export = tmp / "export.zip"
    make_zip(export, {
        "conversations.json": b'[{"title":"secret title xyz"}]',
        "messages.csv": b"private body qqq",
        "ip_logs.csv": b"1.2.3.4",
        "photos/cat.jpg": b"\xff\xd8fake",
        "readme.txt": b"hello",
    })
    code, out, _ = run(str(export))
    check("plain run exits 0", code == 0)
    check("sensitive categories reported",
          "private messages" in out and "ip / login logs" in out)
    check("file contents never printed",
          "secret title xyz" not in out and "private body qqq" not in out
          and "1.2.3.4" not in out)
    check("inventory counts files", "5 file(s)" in out)

    # 2. --check fails when sensitive files exist; --totals-only hides names.
    code, out, _ = run("--check", "--totals-only", str(export))
    check("--check exits 1 on sensitive export", code == 1)
    check("--totals-only hides file names",
          "messages.csv" not in out and "ip_logs.csv" not in out
          and "private messages: 2 file(s)" in out)

    # 3. Clean archive passes --check.
    clean = tmp / "clean.zip"
    make_zip(clean, {"notes/readme.md": b"hi", "data/table.csv": b"a,b"})
    code, out, _ = run("--check", str(clean))
    check("clean archive passes --check", code == 0
          and "none by name" in out)

    # 4. Unsafe entries: traversal, absolute path, symlink, executable,
    #    nested archive, duplicate names.
    evil = tmp / "evil.zip"
    link_attr = (stat.S_IFLNK | 0o777) << 16
    with zipfile.ZipFile(evil, "w") as zf:
        zf.writestr("../escape.txt", b"x")
        zf.writestr("/abs/path.txt", b"x")
        info = zipfile.ZipInfo("link.txt")
        info.external_attr = link_attr
        zf.writestr(info, b"/etc/passwd")
        zf.writestr("setup.exe", b"MZ")
        zf.writestr("inner.zip", b"PK")
        zf.writestr("dup.txt", b"one")
        zf.writestr("dup.txt", b"two")
        zf.writestr("Case.txt", b"a")
        zf.writestr("case.txt", b"b")
    code, out, _ = run("--check", str(evil))
    check("unsafe archive fails --check", code == 1)
    for needle in ("path traversal", "absolute path", "symlink",
                   "executable file", "nested archive",
                   "duplicate entry names: 1",
                   "case-insensitive name collisions: 1"):
        check(f"flag reported: {needle}", needle in out)

    # 5. JSON report structure + totals-only JSON hides names.
    code, out, _ = run("--json", str(export))
    data = json.loads(out)
    check("json report parses", code == 0 and data[0]["files"] == 5
          and data[0]["uncompressed_bytes"] > 0)
    check("json sensitive names listed",
          "messages.csv" in data[0]["sensitive_categories"]
          ["private messages"])
    code, out, _ = run("--json", "--totals-only", str(export))
    data = json.loads(out)
    check("totals-only json hides names",
          "messages.csv" not in out
          and data[0]["sensitive_categories"]["private messages"] == 2)

    # 6. Multiple parts in one run (split exports).
    code, out, _ = run(str(export), str(clean))
    check("multiple archives inventoried", code == 0
          and out.count("file(s),") >= 2)

    # 7. Extracted folder mode, including a symlink inside.
    folder = tmp / "extracted"
    (folder / "sub").mkdir(parents=True)
    (folder / "sub" / "location_history.json").write_text("{}")
    (folder / "notes.txt").write_text("hi")
    (folder / "link").symlink_to(folder / "notes.txt")
    code, out, _ = run("--check", str(folder))
    check("folder mode flags location + symlink",
          code == 1 and "location" in out and "symlink" in out)

    # 8. Missing / non-zip input is exit 2, not a crash.
    code, _, err = run(str(tmp / "nope.zip"))
    check("missing file exits 2", code == 2 and "error" in err)
    notzip = tmp / "not.zip"
    notzip.write_bytes(b"this is not a zip")
    code, _, err = run(str(notzip))
    check("non-zip file exits 2", code == 2 and "error" in err)

    # 9. Extreme compression ratio on a large entry is flagged.
    bomb = tmp / "bomb.zip"
    make_zip(bomb, {"big.bin": b"\0" * (12 * 1024 * 1024)})
    code, out, _ = run(str(bomb))
    check("extreme compression ratio flagged",
          "extreme compression ratio" in out)

print(f"\n{passed} checks passed")
