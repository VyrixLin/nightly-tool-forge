#!/usr/bin/env python3
"""Self-contained tests for har-sanitize. Fake values only."""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tool import is_sensitive_name, sanitize_har  # noqa: E402

failures = []


def check(name, cond):
    print(("ok  " if cond else "FAIL"), name)
    if not cond:
        failures.append(name)


jwt = "eyJ" + "a" * 12 + "." + "b" * 12 + "." + "c" * 12
fake_key = "sk-" + "x" * 24

HAR = {
    "log": {
        "version": "1.2",
        "entries": [
            {
                "request": {
                    "method": "POST",
                    "url": "https://user:hunter2pass@api.example.com/login?next=/home&access_token=tok12345",
                    "headers": [
                        {"name": "Authorization", "value": f"Bearer {jwt}"},
                        {"name": "Cookie", "value": "session=abc123; theme=dark"},
                        {"name": "X-Api-Key", "value": fake_key},
                        {"name": "X-Tenant-Id", "value": "tenant-42"},
                        {"name": "User-Agent", "value": "TestBrowser/1.0"},
                    ],
                    "cookies": [{"name": "session", "value": "abc123"}],
                    "queryString": [
                        {"name": "next", "value": "/home"},
                        {"name": "access_token", "value": "tok12345"},
                    ],
                    "postData": {
                        "mimeType": "application/json",
                        "text": json.dumps({"username": "alice", "password": "hunter2pass",
                                            "nested": {"refreshToken": "ref999"}}),
                    },
                },
                "response": {
                    "status": 200,
                    "redirectURL": "https://api.example.com/cb?code=oauthcode1&state=xyz",
                    "headers": [
                        {"name": "Set-Cookie", "value": "session=abc123; HttpOnly"},
                        {"name": "Content-Type", "value": "application/json"},
                    ],
                    "cookies": [{"name": "session", "value": "abc123"}],
                    "content": {
                        "mimeType": "application/json",
                        "text": json.dumps({"ok": True, "note": f"key is {fake_key}",
                                            "contact": "alice@example.com"}),
                    },
                },
            },
            {
                "request": {
                    "method": "GET",
                    "url": "https://example.com/search?q=hello+world&page=2",
                    "headers": [{"name": "Accept", "value": "text/html"}],
                    "cookies": [],
                    "queryString": [{"name": "q", "value": "hello world"}],
                },
                "response": {"status": 404, "headers": [], "cookies": [],
                             "content": {"mimeType": "text/plain", "text": "not found"}},
            },
        ],
    }
}

clean, counts = sanitize_har(copy.deepcopy(HAR), extra_names=["x-tenant-id"])
blob = json.dumps(clean)
for leaked in ["hunter2pass", "tok12345", jwt, "abc123", fake_key,
               "tenant-42", "ref999", "oauthcode1"]:
    check(f"redacts {leaked[:16]}", leaked not in blob)
check("username and next kept", "alice" in blob and "/home" in blob)
check("user-agent kept", "TestBrowser/1.0" in blob)
check("bearer scheme kept", "Bearer [REDACTED]" in blob)
check("harmless query kept", "hello" in blob and "page=2" in blob)
check("email kept by default", "alice@example.com" in blob)
check("counts cover categories",
      counts.get("cookies", 0) >= 3 and counts.get("auth_headers") == 1
      and counts.get("url_params", 0) >= 2 and counts.get("body_fields", 0) >= 2)
check("name matching avoids monkey", not is_sensitive_name("monkey", set()))
check("name matching catches camelCase", is_sensitive_name("refreshToken", set()))

clean2, _ = sanitize_har(copy.deepcopy(HAR), strip_bodies=True, redact_emails=True)
blob2 = json.dumps(clean2)
check("strip-bodies empties bodies", "alice" not in blob2 and "not found" not in blob2)
check("redact-emails works", "alice@example.com" not in blob2)

try:
    sanitize_har({"nope": 1})
    check("rejects non-HAR", False)
except ValueError:
    check("rejects non-HAR", True)

# CLI: --check exit codes and stdout output.
tool = str(Path(__file__).parent / "tool.py")
with tempfile.TemporaryDirectory() as tmp:
    src = Path(tmp) / "in.har"
    src.write_text(json.dumps(HAR), encoding="utf-8")
    r = subprocess.run([sys.executable, tool, str(src), "--check"],
                       capture_output=True, text=True)
    check("--check exits 1 on secrets", r.returncode == 1 and "hunter2pass" not in r.stderr)
    r = subprocess.run([sys.executable, tool, str(src)], capture_output=True, text=True)
    check("cli stdout is clean HAR", r.returncode == 0 and "abc123" not in r.stdout
          and json.loads(r.stdout)["log"]["entries"])
    clean_path = Path(tmp) / "clean.har"
    clean_path.write_text(r.stdout, encoding="utf-8")
    r = subprocess.run([sys.executable, tool, str(clean_path), "--check"],
                       capture_output=True, text=True)
    check("--check exits 0 after sanitize", r.returncode == 0)
    r = subprocess.run([sys.executable, tool, "-"], input=json.dumps(HAR),
                       capture_output=True, text=True)
    check("stdin mode", r.returncode == 0 and "tok12345" not in r.stdout)

print("ALL PASS" if not failures else f"{len(failures)} FAILURES")
raise SystemExit(1 if failures else 0)
