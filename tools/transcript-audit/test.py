#!/usr/bin/env python3
"""Tests for transcript-audit. Fictional data only, built dynamically."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tool  # noqa: E402

FAKE_KEY = "sk-" + "a" * 24
FAKE_PW = "demo-password-123"


def sample() -> str:
    rows = [
        {"type": "user", "message": {"role": "user",
         "content": "mail me at demo.user@example.com or +852 9123 4567"}},
        {"type": "assistant", "message": {"role": "assistant",
         "content": [{"type": "tool_use", "name": "Bash",
                      "input": {"command": "env"}}]}},
        {"type": "user", "message": {"role": "user", "content": [
            {"type": "tool_result",
             "content": "x" * 500 + f" API_KEY={FAKE_KEY} password={FAKE_PW}"}]}},
        {"type": "assistant", "message": {"role": "assistant",
         "content": "done, see https://demo:demo-pass-9@db.example.com/x"}},
    ]
    return "\n".join(json.dumps(r) for r in rows) + "\nnot json at all\n\n"


def run_cli(args, stdin=None):
    return subprocess.run([sys.executable, str(HERE / "tool.py"), *args],
                          input=stdin, text=True, capture_output=True)


def main() -> int:
    checks = []

    def check(name, cond):
        checks.append((name, bool(cond)))
        print(("ok  " if cond else "FAIL") + " " + name)

    r = tool.audit_text(sample(), "demo.jsonl")
    check("lines counted", r["lines"] == 6)
    check("blank counted", r["blank_lines"] == 1)
    check("parsed counted", r["parsed_lines"] == 4)
    check("bad json located", r["bad_json_lines"] == [5])
    check("tool_output kind", r["kinds"].get("tool_output") == 1)
    check("tool_call kind", r["kinds"].get("tool_call") == 1)
    check("tool share dominant", r["tool_output_share"] > 0.5)
    check("api key counted once", r["secrets"].get("api_key") == 1)
    check("password assignment counted", r["secrets"].get("secret_assignment") == 1)
    check("url credentials counted", r["secrets"].get("url_credentials") == 1)
    check("secret lines recorded", r["secret_lines"].get("api_key") == [3])
    # 2: the plain address plus the userinfo@host part of the demo URL.
    check("email counted", r["personal"].get("email") == 2)
    check("hk phone counted", r["personal"].get("phone_cn_hk") == 1)
    check("largest is tool output", r["largest_lines"][0]["kind"] == "tool_output")

    clean = tool.audit_text(json.dumps(
        {"role": "user", "content": "password=[REDACTED] token=${TOKEN}"}) + "\n")
    check("placeholders not flagged", not clean["secrets"])

    bearer = tool.audit_text(json.dumps(
        {"role": "tool", "content": "Authorization: Bearer " + "b" * 20}) + "\n")
    check("bearer counted", bearer["secrets"].get("bearer_token") == 1)

    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "s.jsonl"
        p.write_text(sample(), encoding="utf-8")
        out = run_cli([str(p)])
        check("cli exit 0", out.returncode == 0)
        check("cli never prints key", FAKE_KEY not in out.stdout)
        check("cli never prints password", FAKE_PW not in out.stdout)
        check("cli never prints email", "demo.user@example.com" not in out.stdout)
        out = run_cli(["--check", str(p)])
        check("--check exit 1 on secrets", out.returncode == 1)
        out = run_cli(["--json", "--no-line-numbers", str(p)])
        payload = json.loads(out.stdout)
        check("--json shape", payload["total"]["files"] == 1
              and payload["files"][0]["secret_lines"] == {})
        check("--json never prints values", FAKE_KEY not in out.stdout
              and FAKE_PW not in out.stdout)
        sub = Path(tmp) / "proj"
        sub.mkdir()
        (sub / "a.jsonl").write_text(sample(), encoding="utf-8")
        (sub / "b.jsonl").write_text(
            json.dumps({"role": "user", "content": "hi"}) + "\n", encoding="utf-8")
        out = run_cli([str(sub)])
        check("directory scan + total", out.returncode == 0 and "TOTAL: 2 file(s)" in out.stdout)
        out = run_cli([str(Path(tmp) / "missing.jsonl")])
        check("missing file exit nonzero", out.returncode != 0)

    out = run_cli(["-"], stdin=sample())
    check("stdin mode", out.returncode == 0 and "<stdin>" in out.stdout)
    out = run_cli(["-"], stdin="")
    check("empty stdin exit 2", out.returncode == 2)
    out = run_cli(["--help"])
    check("--help works", out.returncode == 0 and "Examples" in out.stdout)

    failed = [n for n, ok in checks if not ok]
    print(f"{len(checks) - len(failed)}/{len(checks)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
