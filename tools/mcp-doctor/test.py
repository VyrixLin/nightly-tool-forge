#!/usr/bin/env python3
"""Tests for mcp-doctor. Run: python3 test.py (exit 0 = all pass)."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).with_name("tool.py")
FAKE_SECRET = "sk-" + "a" * 24  # assembled so no literal secret sits in the repo
passed = 0


def run(files, extra=()):
    """files: {relative path: text}. Returns (exit code, stdout)."""
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for rel, text in files.items():
            p = Path(tmp) / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
            paths.append(str(p))
        result = subprocess.run([sys.executable, str(TOOL), *paths, *extra],
                                capture_output=True, text=True)
        return result.returncode, result.stdout


def check(label, condition):
    global passed
    assert condition, label
    passed += 1
    print(f"ok {passed}: {label}")


# 1. Clean Claude-style JSON passes.
code, out = run({".mcp.json": json.dumps({"mcpServers": {
    "docs": {"command": "uvx", "args": ["docs-mcp"], "env": {"API_KEY": "${API_KEY}"}}}})})
check("clean JSON exits 0", code == 0 and "0 error(s), 0 warning(s)" in out)

# 2. Wrong root key (Codex style in JSON) is an error.
code, out = run({".mcp.json": json.dumps({"mcp_servers": {"docs": {"command": "uvx"}}})})
check("mcp_servers in JSON flagged", code == 1 and "mcpServers" in out)

# 3. Server with neither command nor url.
code, out = run({".mcp.json": json.dumps({"mcpServers": {"docs": {"args": []}}})})
check("missing transport flagged", code == 1 and "neither `command` nor `url`" in out)

# 4. command as a list.
code, out = run({".mcp.json": json.dumps({"mcpServers": {"docs": {"command": ["uvx", "docs-mcp"]}}})})
check("command list flagged", code == 1 and "single string" in out)

# 5. Literal secret in env: warning only, value never printed; --strict fails.
cfg = json.dumps({"mcpServers": {"docs": {"command": "uvx", "env": {"API_KEY": FAKE_SECRET}}}})
code, out = run({".mcp.json": cfg})
check("literal secret warns, value hidden", code == 0 and "warning" in out and FAKE_SECRET not in out)
code, out = run({".mcp.json": cfg}, extra=("--strict",))
check("--strict turns warning into exit 1", code == 1)

# 6. Plain-http remote URL warns; https is fine.
code, out = run({".mcp.json": json.dumps({"mcpServers": {
    "remote": {"type": "http", "url": "http://example.com/mcp"}}})})
check("plain http warns", code == 0 and "plain http" in out)
code, out = run({".mcp.json": json.dumps({"mcpServers": {
    "remote": {"type": "http", "url": "https://example.com/mcp",
               "headers": {"Authorization": "Bearer ${TOKEN}"}}}})})
check("https + placeholder header clean", code == 0 and "0 warning(s)" in out)

# 7. Invalid JSON reports line/col.
code, out = run({".mcp.json": '{"mcpServers": {'})
check("invalid JSON flagged", code == 1 and "invalid JSON" in out)

# 8. VS Code `servers` root is accepted.
code, out = run({"mcp.json": json.dumps({"servers": {"docs": {"command": "uvx"}}})})
check("VS Code servers root ok", code == 0)

# 9. Clean Codex TOML passes.
code, out = run({"config.toml": '[mcp_servers.docs]\ncommand = "uvx"\nargs = ["docs-mcp"]\nenv_vars = ["API_KEY"]\n'})
check("clean TOML exits 0", code == 0 and "1 server(s)" in out)

# 10. JSON-style table in TOML is an error.
code, out = run({"config.toml": '[mcpServers.docs]\ncommand = "uvx"\n'})
check("mcpServers table in TOML flagged", code == 1 and "mcp_servers" in out)

# 11. Codex: headers instead of http_headers warns; bad timeout errors.
code, out = run({"config.toml": '[mcp_servers.r]\nurl = "https://example.com/mcp"\n[mcp_servers.r.headers]\nX = "y"\n'})
check("Codex headers warning", "http_headers" in out)
code, out = run({"config.toml": '[mcp_servers.docs]\ncommand = "uvx"\nstartup_timeout_sec = 0\n'})
check("bad startup_timeout_sec flagged", code == 1 and "startup_timeout_sec" in out)

# 12. Directory scan finds known files.
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / ".mcp.json").write_text(json.dumps({"mcpServers": {"a": {"command": "uvx"}}}))
    (root / ".codex").mkdir()
    (root / ".codex" / "config.toml").write_text('[mcp_servers.b]\ncommand = "uvx"\n')
    result = subprocess.run([sys.executable, str(TOOL), tmp], capture_output=True, text=True)
check("directory scan finds both dialects",
      result.returncode == 0 and "2 file(s), 2 server(s)" in result.stdout)

# 13. JSON output is structured and hides values.
code, out = run({".mcp.json": cfg}, extra=("--format", "json"))
data = json.loads(out)
check("json format structured", data["warnings"] == 1 and FAKE_SECRET not in out)

# 14. Missing file exits 2.
result = subprocess.run([sys.executable, str(TOOL), "/nonexistent/.mcp.json"],
                        capture_output=True, text=True)
check("missing file exits 2", result.returncode == 2)

print(f"PASS: {passed} assertions")
