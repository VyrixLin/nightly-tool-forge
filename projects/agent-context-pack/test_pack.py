#!/usr/bin/env python3
"""Tests for agent-context-pack pack.py. Run: python3 test_pack.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PASS = 0


def check(cond, label):
    global PASS
    assert cond, label
    PASS += 1
    print(f"ok {PASS}: {label}")


def run(*args):
    return subprocess.run([sys.executable, str(HERE / "pack.py"), *args],
                          capture_output=True, text=True)


with tempfile.TemporaryDirectory() as td:
    base = Path(td)
    (base / "src").mkdir()
    (base / "src" / "main.py").write_text("print('hello')\n")
    (base / "src" / "big.txt").write_text("x" * 5000)
    (base / "notes.md").write_text("# Notes\nremember this\n")
    (base / "node_modules").mkdir()
    (base / "node_modules" / "junk.js").write_text("junk")
    (base / "img.png").write_bytes(b"\x89PNG\x00\x01")
    (base / "bin.dat").write_bytes(b"a\x00b")
    (base / "config.txt").write_text("api_key=sk-demo1234567890abcdef\n")

    out = base / "context.md"
    r = run(str(base), "-o", str(out), "--title", "demo", "--max-file-kb", "1")
    text = out.read_text()
    check(r.returncode == 0, "pack exits 0")
    check("# Context pack: demo" in text, "title in pack")
    check("Not redacted yet" in text, "pack warns it is not redacted")
    check("print('hello')" in text, "file contents included")
    check("junk" not in text, "node_modules ignored")
    check("Truncated at 1024 bytes" in text, "big file truncated with note")
    check("binary file(s) skipped" in text, "binary skipped and noted")

    r = run(str(base / "config.txt"), "--warn-secrets")
    check("secret-like patterns:" in r.stderr, "secret count reported")
    count = int(r.stderr.split("secret-like patterns:")[1].split()[0])
    check(count >= 1, "secret-like pattern counted")

    r = run(str(base / "missing"))
    check(r.returncode == 2, "missing path exits 2")

    r = run(str(base / "notes.md"), str(base / "notes.md"))
    check(r.stdout.count("## `") == 1, "duplicate paths deduped")

print(f"\n{PASS} tests passed")
