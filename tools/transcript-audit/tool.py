#!/usr/bin/env python3
"""Audit an AI-agent session transcript (JSONL) locally, counts only.

Agent transcripts quietly accumulate whatever the agent saw: shell output,
file contents, tokens, database URLs. Before sharing one in a bug report or
deciding whether to delete it, this tool reports what is inside *without
ever printing a value*: line/role counts, how much of the file is tool
output, the largest lines, and secret / personal-data category counts with
line numbers so you can inspect them yourself.

Read-only. Zero dependencies. Nothing is uploaded, modified or deleted.

Usage:
    python3 tool.py session.jsonl
    python3 tool.py ~/.claude/projects/            # scan *.jsonl recursively
    cat session.jsonl | python3 tool.py -
    python3 tool.py --check session.jsonl          # exit 1 if secrets found
    python3 tool.py --json --no-line-numbers session.jsonl
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

# (category, pattern, group holding the sensitive value or 0 for whole match)
SECRET_PATTERNS = [
    ("private_key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), 0),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"), 0),
    ("api_key", re.compile(
        r"\b(?:sk-(?:proj-|ant-)?[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}"
        r"|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{20,}"
        r"|xox[baprs]-[A-Za-z0-9-]{10,})\b"), 0),
    ("bearer_token", re.compile(r"(?i)\bbearer\s+([A-Za-z0-9._~+/=-]{12,})"), 1),
    ("url_credentials", re.compile(r"://[^/\s:@\"']+:([^/\s:@\"']+)@"), 1),
    ("secret_assignment", re.compile(
        r"(?i)\b(?:password|passwd|secret|token|api[_-]?key|access[_-]?key)"
        r"\s*[:=]\s*[\"']?([^\s,;\"']{4,})"), 1),
]
PERSONAL_PATTERNS = [
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), 0),
    ("phone_cn_hk", re.compile(r"(?:\+?86[ -]?)?1[3-9]\d{9}\b|\+852[ -]?[569]\d{3}[ -]?\d{4}\b"), 0),
    ("ipv4", re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"), 0),
]
PLACEHOLDERS = {
    "redacted", "[redacted]", "changeme", "example", "placeholder",
    "your-password", "your_password", "xxx", "xxxx", "null", "none",
    "true", "false", "${password}", "$password",
}
TOOL_MARKERS = ("tool_result", "toolResult", "function_call_output", "tool_output")
TOOL_CALL_MARKERS = ("tool_use", "toolUse", "function_call", "tool_call")


def _is_placeholder(value: str) -> bool:
    v = value.strip().strip("\"'").lower()
    return v in PLACEHOLDERS or v.startswith(("${", "<")) or set(v) <= {"x", "*", "."}


def count_patterns(text: str, patterns) -> Counter:
    """Count non-overlapping matches per category; values are never kept."""
    candidates = []
    for prio, (label, pattern, group) in enumerate(patterns):
        for m in pattern.finditer(text):
            value = m.group(group)
            if value is None or _is_placeholder(value):
                continue
            start = m.start(group)
            candidates.append((prio, start, start + len(value), label))
    candidates.sort(key=lambda c: (c[0], c[1], -(c[2] - c[1])))
    counts: Counter = Counter()
    occupied: list[tuple[int, int]] = []
    for _prio, start, end, label in candidates:
        if any(start < o_end and end > o_start for o_start, o_end in occupied):
            continue
        occupied.append((start, end))
        counts[label] += 1
    return counts


def _walk(obj, keys: set, strings: list) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.add(str(k))
            if k in ("type", "role") and isinstance(v, str):
                strings.append(("kind:" + v, 0))
            _walk(v, keys, strings)
    elif isinstance(obj, list):
        for item in obj:
            _walk(item, keys, strings)
    elif isinstance(obj, str):
        strings.append(("text", len(obj)))


def classify(obj) -> str:
    """Best-effort line kind across Claude Code / Codex / generic JSONL."""
    if not isinstance(obj, dict):
        return "other"
    keys: set = set()
    strings: list = []
    _walk(obj, keys, strings)
    kinds = {s[0][5:] for s in strings if s[0].startswith("kind:")}
    blob = " ".join(kinds) + " " + " ".join(keys)
    if any(m in blob for m in TOOL_MARKERS):
        return "tool_output"
    if any(m in blob for m in TOOL_CALL_MARKERS):
        return "tool_call"
    for role in ("user", "assistant", "system", "developer"):
        if role in kinds:
            return role
    top = obj.get("type")
    if isinstance(top, str) and top:
        return top[:40]
    return "other"


def audit_text(text: str, name: str = "<stdin>") -> dict:
    lines = text.splitlines()
    report = {
        "file": name,
        "bytes": len(text.encode("utf-8", "replace")),
        "lines": len(lines),
        "blank_lines": 0,
        "parsed_lines": 0,
        "bad_json_lines": [],
        "kinds": Counter(),
        "chars_by_kind": Counter(),
        "secrets": Counter(),
        "secret_lines": {},
        "personal": Counter(),
        "largest_lines": [],
    }
    sized = []
    for lineno, line in enumerate(lines, 1):
        if not line.strip():
            report["blank_lines"] += 1
            continue
        try:
            obj = json.loads(line)
            report["parsed_lines"] += 1
            kind = classify(obj)
        except (ValueError, RecursionError):
            report["bad_json_lines"].append(lineno)
            kind = "unparsed"
        report["kinds"][kind] += 1
        report["chars_by_kind"][kind] += len(line)
        sized.append((len(line.encode("utf-8", "replace")), lineno, kind))
        for label, n in count_patterns(line, SECRET_PATTERNS).items():
            report["secrets"][label] += n
            report["secret_lines"].setdefault(label, []).append(lineno)
        for label, n in count_patterns(line, PERSONAL_PATTERNS).items():
            report["personal"][label] += n
    sized.sort(reverse=True)
    report["largest_lines"] = [
        {"line": ln, "bytes": b, "kind": k} for b, ln, k in sized[:5]
    ]
    total_chars = sum(report["chars_by_kind"].values())
    report["tool_output_share"] = (
        round(report["chars_by_kind"].get("tool_output", 0) / total_chars, 4)
        if total_chars else 0.0
    )
    return report


def merge(reports: list[dict]) -> dict:
    total = {
        "files": len(reports),
        "bytes": sum(r["bytes"] for r in reports),
        "lines": sum(r["lines"] for r in reports),
        "parsed_lines": sum(r["parsed_lines"] for r in reports),
        "bad_json_lines": sum(len(r["bad_json_lines"]) for r in reports),
        "kinds": Counter(),
        "chars_by_kind": Counter(),
        "secrets": Counter(),
        "personal": Counter(),
    }
    for r in reports:
        total["kinds"].update(r["kinds"])
        total["chars_by_kind"].update(r["chars_by_kind"])
        total["secrets"].update(r["secrets"])
        total["personal"].update(r["personal"])
    total_chars = sum(total["chars_by_kind"].values())
    total["tool_output_share"] = (
        round(total["chars_by_kind"].get("tool_output", 0) / total_chars, 4)
        if total_chars else 0.0
    )
    return total


def _plain(obj):
    if isinstance(obj, Counter):
        return dict(sorted(obj.items()))
    if isinstance(obj, dict):
        return {k: _plain(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_plain(v) for v in obj]
    return obj


def print_report(reports: list[dict], show_lines: bool) -> None:
    for r in reports:
        print(f"{r['file']}: {r['lines']} line(s), {r['bytes']} byte(s), "
              f"{r['parsed_lines']} parsed, {len(r['bad_json_lines'])} bad JSON")
        if r["bad_json_lines"]:
            print("  bad JSON line(s): " + ", ".join(map(str, r["bad_json_lines"][:20])))
        kinds = ", ".join(f"{k}={v}" for k, v in sorted(r["kinds"].items()))
        print(f"  kinds: {kinds or 'none'}")
        print(f"  tool output share: {r['tool_output_share']:.1%} of characters")
        if r["largest_lines"]:
            big = ", ".join(f"line {x['line']} ({x['bytes']}B, {x['kind']})"
                            for x in r["largest_lines"])
            print(f"  largest: {big}")
        if r["secrets"]:
            for label in sorted(r["secrets"]):
                where = ""
                if show_lines:
                    where = " on line(s) " + ", ".join(
                        map(str, r["secret_lines"][label][:20]))
                print(f"  secret-like [{label}]: {r['secrets'][label]}{where}")
        else:
            print("  secret-like: none found")
        if r["personal"]:
            personal = ", ".join(f"{k}={v}" for k, v in sorted(r["personal"].items()))
            print(f"  personal-data-like: {personal}")
    if len(reports) > 1:
        t = merge(reports)
        print(f"TOTAL: {t['files']} file(s), {t['lines']} line(s), "
              f"tool output share {t['tool_output_share']:.1%}, "
              f"secret-like {sum(t['secrets'].values())}, "
              f"personal-data-like {sum(t['personal'].values())}")
    print("Counts only: no transcript values were printed. "
          "Pattern matches can be false positives; inspect the lines yourself.")


def collect_inputs(paths: list[str]) -> list[tuple[str, str]]:
    items = []
    for raw in paths:
        if raw == "-":
            items.append(("<stdin>", sys.stdin.read()))
            continue
        p = Path(raw)
        if p.is_dir():
            files = sorted(p.rglob("*.jsonl"))
            if not files:
                raise SystemExit(f"error: no .jsonl files under {raw}")
            for f in files:
                items.append((str(f), f.read_text(encoding="utf-8", errors="replace")))
        elif p.is_file():
            items.append((str(p), p.read_text(encoding="utf-8", errors="replace")))
        else:
            raise SystemExit(f"error: not found: {raw}")
    return items


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit an agent session transcript (JSONL) locally. "
                    "Counts only; never prints values, never modifies files.",
        epilog="Examples:\n"
               "  python3 tool.py session.jsonl\n"
               "  python3 tool.py --check ~/.claude/projects/\n"
               "  cat session.jsonl | python3 tool.py --json -",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="+",
                        help="JSONL file(s), a directory scanned for *.jsonl, or - for stdin")
    parser.add_argument("--check", action="store_true",
                        help="exit 1 if any secret-like pattern is found")
    parser.add_argument("--json", action="store_true", help="print JSON report")
    parser.add_argument("--no-line-numbers", action="store_true",
                        help="hide line numbers (safer to paste the report)")
    args = parser.parse_args(argv)

    try:
        items = collect_inputs(args.paths)
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not items or all(not text.strip() for _name, text in items):
        print("error: input is empty", file=sys.stderr)
        return 2

    reports = [audit_text(text, name) for name, text in items]
    if args.json:
        payload = {"files": [_plain(r) for r in reports],
                   "total": _plain(merge(reports))}
        if args.no_line_numbers:
            for f in payload["files"]:
                f["secret_lines"] = {}
                f["bad_json_lines"] = len(f["bad_json_lines"])
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print_report(reports, show_lines=not args.no_line_numbers)
    if args.check and any(r["secrets"] for r in reports):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
