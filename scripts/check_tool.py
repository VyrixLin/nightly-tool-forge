#!/usr/bin/env python3
"""Quality gate for a nightly-tool-forge tool directory."""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

SECRET_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


def fail(message: str) -> int:
    print(f"FAIL: {message}")
    return 1


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: python3 scripts/check_tool.py tools/<slug>")
        return 2

    tool_dir = Path(argv[1]).resolve()
    if not tool_dir.is_dir():
        return fail(f"tool directory not found: {tool_dir}")

    readme = tool_dir / "README.md"
    if not readme.is_file() or len(readme.read_text(encoding="utf-8").strip()) < 80:
        return fail("README.md is missing or too short")
    if "已知限制" not in readme.read_text(encoding="utf-8"):
        return fail("README.md must include a 已知限制 section")

    has_python_tool = (tool_dir / "tool.py").is_file()
    has_web_tool = (tool_dir / "index.html").is_file()
    if has_python_tool == has_web_tool:
        return fail("provide exactly one of tool.py or index.html")

    for path in tool_dir.rglob("*"):
        if path.is_file() and path.suffix.lower() in {".py", ".html", ".js", ".md", ".txt"}:
            text = path.read_text(encoding="utf-8", errors="ignore")
            for pattern in SECRET_PATTERNS:
                if pattern.search(text):
                    return fail(f"possible secret found in {path}")

    if has_python_tool:
        test_file = tool_dir / "test.py"
        if not test_file.is_file():
            return fail("Python tools must include test.py")
        result = subprocess.run(
            [sys.executable, str(test_file)],
            cwd=tool_dir,
            text=True,
            capture_output=True,
            timeout=120,
            check=False,
        )
        if result.returncode != 0:
            print(result.stdout)
            print(result.stderr, file=sys.stderr)
            return fail("test.py did not pass")

    print(f"PASS: {tool_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
