#!/usr/bin/env python3
"""mcp-doctor: check MCP client config files locally for silent-failure mistakes.

Claude Code / Claude Desktop / Cursor read JSON with a top-level
``mcpServers`` object, VS Code reads JSON with ``servers``, and Codex reads
TOML with ``[mcp_servers.<name>]`` tables. Mixing those up usually fails
silently: the client starts, the server simply is not there. This tool
checks config files for the common mistakes -- wrong root key/table, a
server with neither ``command`` nor ``url``, ``command`` written as a list,
non-string ``args``/``env`` values, plain-http remote URLs, and literal
secret-looking values sitting in a file that may be committed to git.

Zero dependencies, no network, read-only. Findings name files, servers and
keys only -- values are never printed.

Examples:
    python3 tool.py .mcp.json
    python3 tool.py ~/.codex/config.toml .cursor/mcp.json
    python3 tool.py .                 # scan a project dir for known files
    python3 tool.py .mcp.json --format json --strict
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

try:
    import tomllib
except ModuleNotFoundError:  # Python < 3.11
    tomllib = None

# Value shapes that look like a real credential rather than a placeholder.
SECRET_VALUE = re.compile(
    r"(?:sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{16,}"
    r"|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|Bearer\s+[A-Za-z0-9._-]{16,})"
)
PLACEHOLDER = re.compile(r"^\s*(?:\$\{[^}]+\}|\$[A-Z_][A-Z0-9_]*|<[^>]+>|your[-_ ].*|changeme|xxx+|\.\.\.)\s*$", re.I)

KNOWN_FILES = [".mcp.json", ".cursor/mcp.json", ".vscode/mcp.json",
               ".codex/config.toml", "claude_desktop_config.json"]


class Finding:
    def __init__(self, level: str, path: str, server: str, message: str):
        self.level, self.path, self.server, self.message = level, path, server, message

    def as_dict(self) -> dict:
        return {"level": self.level, "file": self.path,
                "server": self.server, "message": self.message}


def looks_secret(value: str) -> bool:
    return bool(SECRET_VALUE.search(value)) and not PLACEHOLDER.match(value)


def check_url(findings, path, server, url):
    if not isinstance(url, str):
        findings.append(Finding("error", path, server, "`url` must be a string"))
        return
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https"):
        findings.append(Finding("error", path, server,
                                f"`url` scheme is not http/https (got {parts.scheme or 'none'})"))
    elif parts.scheme == "http" and parts.hostname not in ("localhost", "127.0.0.1", "::1"):
        findings.append(Finding("warning", path, server,
                                "remote `url` uses plain http; tokens would travel unencrypted"))


def check_string_map(findings, path, server, field, value, secret_scan=True):
    if not isinstance(value, dict):
        findings.append(Finding("error", path, server, f"`{field}` must be an object/table of strings"))
        return
    for key, val in value.items():
        if not isinstance(val, str):
            findings.append(Finding("error", path, server,
                                    f"`{field}.{key}` must be a string"))
        elif secret_scan and looks_secret(val):
            findings.append(Finding("warning", path, server,
                                    f"`{field}.{key}` looks like a literal secret; "
                                    "reference an environment variable instead, especially if this file is committed"))


def check_server(findings, path, name, cfg, dialect):
    """dialect: 'json' (Claude/Cursor/VS Code) or 'toml' (Codex)."""
    if not isinstance(cfg, dict):
        findings.append(Finding("error", path, name, "server entry must be an object/table"))
        return
    command, url = cfg.get("command"), cfg.get("url")
    if command is None and url is None:
        findings.append(Finding("error", path, name,
                                "neither `command` nor `url` set; clients reject or silently skip this server (invalid transport)"))
    if command is not None and url is not None:
        findings.append(Finding("warning", path, name,
                                "both `command` and `url` set; most clients use only one transport"))
    if command is not None and not isinstance(command, str):
        findings.append(Finding("error", path, name,
                                "`command` must be a single string; put the rest in `args`"))
    if url is not None:
        check_url(findings, path, name, url)
    args = cfg.get("args")
    if args is not None:
        if not isinstance(args, list) or not all(isinstance(a, str) for a in args):
            findings.append(Finding("error", path, name, "`args` must be a list of strings"))
        elif any(looks_secret(a) for a in args):
            findings.append(Finding("warning", path, name,
                                    "an `args` entry looks like a literal secret; pass it via env instead"))
    if "env" in cfg:
        check_string_map(findings, path, name, "env", cfg["env"])
    for field in ("headers", "http_headers"):
        if field in cfg:
            check_string_map(findings, path, name, field, cfg[field])
    if dialect == "json":
        stype = cfg.get("type")
        if stype in ("http", "sse", "streamable-http") and command is not None and url is None:
            findings.append(Finding("warning", path, name,
                                    f"`type` is {stype} but only `command` is set; remote types need `url`"))
        if stype == "stdio" and url is not None and command is None:
            findings.append(Finding("warning", path, name,
                                    "`type` is stdio but only `url` is set; stdio needs `command`"))
        if "env_vars" in cfg or "bearer_token_env_var" in cfg:
            findings.append(Finding("warning", path, name,
                                    "`env_vars`/`bearer_token_env_var` are Codex TOML fields; JSON clients ignore them"))
    else:  # toml / Codex
        if "headers" in cfg:
            findings.append(Finding("warning", path, name,
                                    "Codex uses `http_headers`, not `headers`"))
        if "type" in cfg:
            findings.append(Finding("warning", path, name,
                                    "Codex infers transport from `command`/`url`; `type` is ignored"))
        env_vars = cfg.get("env_vars")
        if env_vars is not None and (not isinstance(env_vars, list)
                                     or not all(isinstance(v, str) for v in env_vars)):
            findings.append(Finding("error", path, name, "`env_vars` must be a list of variable names"))
        timeout = cfg.get("startup_timeout_sec")
        if timeout is not None and (not isinstance(timeout, (int, float)) or timeout <= 0):
            findings.append(Finding("error", path, name, "`startup_timeout_sec` must be a positive number"))


def check_json(findings, path, text):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        findings.append(Finding("error", path, "-", f"invalid JSON at line {exc.lineno} col {exc.colno}: {exc.msg}"))
        return 0
    if not isinstance(data, dict):
        findings.append(Finding("error", path, "-", "top level must be a JSON object"))
        return 0
    if "mcp_servers" in data:
        findings.append(Finding("error", path, "-",
                                "root key `mcp_servers` is Codex TOML style; JSON clients expect `mcpServers` (VS Code: `servers`)"))
        return 0
    servers = data.get("mcpServers", data.get("servers"))
    if servers is None:
        findings.append(Finding("error", path, "-",
                                "no `mcpServers` (or VS Code `servers`) object found; clients will see zero servers"))
        return 0
    if not isinstance(servers, dict):
        findings.append(Finding("error", path, "-", "`mcpServers` must be an object mapping name -> server"))
        return 0
    for name, cfg in servers.items():
        check_server(findings, path, name, cfg, "json")
    return len(servers)


def check_toml(findings, path, text):
    if tomllib is None:
        findings.append(Finding("error", path, "-", "TOML checking needs Python 3.11+ (tomllib)"))
        return 0
    try:
        data = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        findings.append(Finding("error", path, "-", f"invalid TOML: {exc}"))
        return 0
    if "mcpServers" in data:
        findings.append(Finding("error", path, "-",
                                "table `[mcpServers]` is JSON-client style; Codex expects `[mcp_servers.<name>]`"))
        return 0
    servers = data.get("mcp_servers")
    if servers is None:
        findings.append(Finding("warning", path, "-",
                                "no `[mcp_servers.<name>]` tables found; Codex will see zero MCP servers in this file"))
        return 0
    if not isinstance(servers, dict):
        findings.append(Finding("error", path, "-", "`mcp_servers` must be a table of servers"))
        return 0
    for name, cfg in servers.items():
        check_server(findings, path, name, cfg, "toml")
    return len(servers)


def collect_paths(inputs):
    paths, problems = [], []
    for raw in inputs:
        p = Path(raw)
        if p.is_dir():
            found = [p / rel for rel in KNOWN_FILES if (p / rel).is_file()]
            if not found:
                problems.append(f"{raw}: no known MCP config files found in directory")
            paths.extend(found)
        elif p.is_file():
            paths.append(p)
        else:
            problems.append(f"{raw}: not found")
    return paths, problems


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Check MCP client configs (Claude/Cursor/VS Code JSON, Codex TOML) "
                    "for silent-failure mistakes. Read-only; values are never printed.",
        epilog="Examples: python3 tool.py .mcp.json | python3 tool.py . | "
               "python3 tool.py ~/.codex/config.toml --strict")
    parser.add_argument("paths", nargs="+", help="config files, or a project directory to scan")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--strict", action="store_true", help="warnings also exit 1 (for CI)")
    args = parser.parse_args(argv)

    paths, problems = collect_paths(args.paths)
    findings, total_servers = [], 0
    for p in paths:
        try:
            text = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            problems.append(f"{p}: cannot read ({exc.__class__.__name__})")
            continue
        if p.suffix == ".toml":
            total_servers += check_toml(findings, str(p), text)
        elif p.suffix == ".json":
            total_servers += check_json(findings, str(p), text)
        else:
            problems.append(f"{p}: unsupported extension (expected .json or .toml)")

    errors = sum(1 for f in findings if f.level == "error")
    warnings = sum(1 for f in findings if f.level == "warning")
    if args.format == "json":
        print(json.dumps({"files": [str(p) for p in paths], "servers": total_servers,
                          "errors": errors, "warnings": warnings,
                          "problems": problems,
                          "findings": [f.as_dict() for f in findings]},
                         ensure_ascii=False, indent=2))
    else:
        for problem in problems:
            print(f"error: {problem}")
        for f in findings:
            print(f"{f.level}: {f.path} [{f.server}] {f.message}")
        print(f"mcp-doctor: {len(paths)} file(s), {total_servers} server(s), "
              f"{errors} error(s), {warnings} warning(s)")
    if problems:
        return 2
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
