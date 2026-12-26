#!/usr/bin/env python3
"""paste-redact: redact secrets/PII locally before pasting text into an AI chat.

Zero dependencies, no network. Same value -> same stable placeholder
(e.g. [EMAIL_1]) so the AI can still follow who is who, and the reply can
be restored locally with --restore.

Examples:
  cat app.log | python3 tool.py > clean.log
  python3 tool.py app.log -o clean.log --map map.json --term 客户甲
  python3 tool.py reply.txt --restore map.json
  python3 tool.py --check app.log   # exit 1 if anything sensitive is found
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# (label, pattern, validator-or-None) in priority order: earlier wins on overlap.
def _luhn(digits: str) -> bool:
    total, alt = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if alt:
            d = d * 2 - 9 if d * 2 > 9 else d * 2
        total += d
        alt = not alt
    return total % 10 == 0


def _cn_id_ok(v: str) -> bool:
    weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    codes = "10X98765432"
    return codes[sum(int(a) * b for a, b in zip(v[:17], weights)) % 11] == v[17].upper()


def _hkid_ok(v: str) -> bool:
    m = re.fullmatch(r"([A-Z]{1,2})(\d{6})\(?([0-9A])\)?", v.upper())
    if not m:
        return False
    letters, digits, check = m.groups()
    vals = [36] if len(letters) == 1 else []
    vals += [ord(c) - 55 for c in letters]  # A=10 .. Z=35
    vals += [int(c) for c in digits]
    total = sum(v * w for v, w in zip(vals, range(9, 1, -1)))
    expect = (11 - total % 11) % 11
    return ("A" if expect == 10 else str(expect)) == check


def _card_ok(v: str) -> bool:
    digits = re.sub(r"[ -]", "", v)
    return 13 <= len(digits) <= 19 and digits.isdigit() and _luhn(digits)


DETECTORS = [
    ("PRIVATE_KEY", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----", re.S), None),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"), None),
    ("API_KEY", re.compile(
        r"\b(?:sk-(?:proj-|ant-)?[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"
        r"|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{20,}|xox[baprs]-[A-Za-z0-9-]{10,})\b"), None),
    ("BEARER", re.compile(r"(?i)(?<=bearer )[A-Za-z0-9._~+/=-]{12,}"), None),
    ("URL_CRED", re.compile(r"(?<=://)[^/\s:@]+:[^/\s:@]+(?=@)"), None),
    ("SECRET_VALUE", re.compile(r"(?i)(?:password|passwd|secret|token|api[_-]?key)\s*[:=]\s*([^\s,;\"']{4,})"), None),
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), None),
    ("CN_ID", re.compile(r"\b[1-9]\d{16}[\dXx]\b"), _cn_id_ok),
    ("HKID", re.compile(r"\b[A-Z]{1,2}\d{6}\([0-9A]\)"), _hkid_ok),
    ("CARD", re.compile(r"\b(?:\d[ -]?){12,18}\d\b"), _card_ok),
    ("PHONE", re.compile(r"(?:\+?86[ -]?)?1[3-9]\d{9}\b|\+852[ -]?[569]\d{3}[ -]?\d{4}\b"), None),
    ("IP", re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b"), None),
]


def find_matches(text: str, terms: list[str]) -> list[tuple[int, int, str, str]]:
    """Return non-overlapping (start, end, label, value), priority-ordered."""
    candidates = []
    for prio, (label, pattern, validator) in enumerate(DETECTORS):
        for m in pattern.finditer(text):
            group = 1 if m.lastindex else 0
            value = m.group(group)
            if validator is None or validator(value):
                candidates.append((prio, m.start(group), m.end(group), label, value))
    for term in terms:
        if term:
            for m in re.finditer(re.escape(term), text):
                candidates.append((len(DETECTORS), m.start(), m.end(), "TERM", m.group()))
    candidates.sort(key=lambda c: (c[0], c[1], -(c[2] - c[1])))
    chosen, occupied = [], []
    for _, start, end, label, value in candidates:
        if any(start < e and end > s for s, e in occupied):
            continue
        occupied.append((start, end))
        chosen.append((start, end, label, value))
    return sorted(chosen)


def redact(text: str, terms: list[str], style: str = "placeholder") -> tuple[str, dict[str, str], dict[str, int]]:
    matches = find_matches(text, terms)
    mapping: dict[str, str] = {}
    by_value: dict[tuple[str, str], str] = {}
    counts: dict[str, int] = {}
    out, last = [], 0
    for start, end, label, value in matches:
        counts[label] = counts.get(label, 0) + 1
        if style == "block":
            replacement = "█" * min(len(value), 12)
        else:
            key = (label, value)
            if key not in by_value:
                n = sum(1 for (lab, _) in by_value if lab == label) + 1
                by_value[key] = f"[{label}_{n}]"
                mapping[by_value[key]] = value
            replacement = by_value[key]
        out.append(text[last:start])
        out.append(replacement)
        last = end
    out.append(text[last:])
    return "".join(out), mapping, counts


def restore(text: str, mapping: dict[str, str]) -> str:
    for placeholder in sorted(mapping, key=len, reverse=True):
        text = text.replace(placeholder, mapping[placeholder])
    return text


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        description="本地脱敏：把日志/报错发给 AI 之前，先替换密钥与个人信息。",
        epilog="示例: cat app.log | python3 tool.py --map map.json > clean.log")
    p.add_argument("input", nargs="?", help="输入文件；省略则读 stdin")
    p.add_argument("-o", "--output", help="输出文件；省略则写 stdout")
    p.add_argument("--map", help="把占位符映射写到此 JSON 文件（内含原文，勿外发）")
    p.add_argument("--restore", metavar="MAP", help="用映射文件把 AI 回复中的占位符还原")
    p.add_argument("--check", action="store_true", help="只检查：发现敏感内容时退出码为 1，只报数量不报原文")
    p.add_argument("--term", action="append", default=[], help="自定义敏感词（人名/公司/项目代号），可重复")
    p.add_argument("--style", choices=["placeholder", "block"], default="placeholder")
    args = p.parse_args(argv)

    text = Path(args.input).read_text(encoding="utf-8") if args.input else sys.stdin.read()

    if args.restore:
        mapping = json.loads(Path(args.restore).read_text(encoding="utf-8"))
        result = restore(text, mapping)
        counts = {}
    else:
        result, mapping, counts = redact(text, args.term, args.style)
        if args.map:
            Path(args.map).write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")
        if counts:
            print("redacted: " + ", ".join(f"{k}×{v}" for k, v in sorted(counts.items())), file=sys.stderr)
        if args.check:
            print(f"{'FOUND' if counts else 'CLEAN'}: {sum(counts.values())} item(s)")
            return 1 if counts else 0

    if args.output:
        Path(args.output).write_text(result, encoding="utf-8")
    else:
        sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
