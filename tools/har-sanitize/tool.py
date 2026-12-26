#!/usr/bin/env python3
"""har-sanitize: redact secrets from a HAR file locally before sharing it.

A HAR export records full URLs, headers, cookies and bodies, so attaching
one to a support ticket or pasting it into an AI chat can hand over a live
session. This tool rewrites the HAR with credential values replaced by
[REDACTED] while keeping the structure (methods, URLs, header names,
status codes) that makes the trace useful for debugging.

Zero dependencies, no network. The report only ever prints counts and
category names, never the redacted values.

Examples:
    python3 tool.py capture.har -o capture.sanitized.har
    python3 tool.py capture.har --check          # exit 1 if secrets found
    cat capture.har | python3 tool.py - > clean.har
    python3 tool.py capture.har --strip-bodies --extra-name x-tenant-id
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

REDACTED = "[REDACTED]"

# Name fragments (split on non-alphanumerics / camelCase) that mark a
# header, query parameter, form field or JSON key as sensitive.
SENSITIVE_PARTS = {
    "password", "passwd", "pwd", "secret", "token", "auth", "authorization",
    "session", "sid", "csrf", "xsrf", "signature", "sig", "credential",
    "credentials", "otp", "private", "refresh", "apikey", "key", "code",
    "cookie", "bearer", "jwt", "passwdhash",
}

AUTH_HEADERS = {"authorization", "proxy-authorization"}
COOKIE_HEADERS = {"cookie", "set-cookie"}

# Token shapes redacted wherever they appear in remaining text.
TOKEN_PATTERNS = [
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),  # JWT
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{8,}"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bAKIA[A-Z0-9]{16}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bAIza[A-Za-z0-9_-]{20,}\b"),
]
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


def name_parts(name: str) -> set[str]:
    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", str(name))
    return {p.lower() for p in re.split(r"[^A-Za-z0-9]+", spaced) if p}


def is_sensitive_name(name: str, extra: set[str]) -> bool:
    lowered = str(name).strip().lower()
    if lowered in extra:
        return True
    return bool(name_parts(name) & SENSITIVE_PARTS)


class Sanitizer:
    def __init__(self, extra_names=(), strip_bodies=False, redact_emails=False):
        self.extra = {n.strip().lower() for n in extra_names if n.strip()}
        self.strip_bodies = strip_bodies
        self.redact_emails = redact_emails
        self.counts: dict[str, int] = {}

    def bump(self, category: str, n: int = 1) -> None:
        if n:
            self.counts[category] = self.counts.get(category, 0) + n

    # -- generic text ----------------------------------------------------
    def scrub_text(self, text: str) -> str:
        out = text
        for pattern in TOKEN_PATTERNS:
            out, n = pattern.subn(REDACTED, out)
            self.bump("token_patterns", n)
        if self.redact_emails:
            out, n = EMAIL_RE.subn(REDACTED, out)
            self.bump("emails", n)
        return out

    def scrub_value(self, key, value):
        """Recursively scrub a parsed JSON body."""
        if is_sensitive_name(key, self.extra) and value not in (None, "", REDACTED):
            self.bump("body_fields")
            return REDACTED
        if isinstance(value, dict):
            return {k: self.scrub_value(k, v) for k, v in value.items()}
        if isinstance(value, list):
            return [self.scrub_value(key, v) for v in value]
        if isinstance(value, str):
            return self.scrub_text(value)
        return value

    def scrub_body_text(self, text: str, mime: str = "") -> str:
        stripped = text.strip()
        if stripped.startswith(("{", "[")):
            try:
                parsed = json.loads(text)
            except ValueError:
                parsed = None
            if parsed is not None:
                return json.dumps(self.scrub_value("", parsed), ensure_ascii=False)
        if "=" in text and ("form" in mime or "&" in text or stripped.count("=") == 1):
            pairs = parse_qsl(text, keep_blank_values=True)
            if pairs and all("=" in chunk for chunk in text.split("&")):
                cleaned = []
                for k, v in pairs:
                    if is_sensitive_name(k, self.extra) and v and v != REDACTED:
                        self.bump("body_fields")
                        v = REDACTED
                    else:
                        v = self.scrub_text(v)
                    cleaned.append((k, v))
                return urlencode(cleaned, safe="[]")
        return self.scrub_text(text)

    # -- HAR pieces --------------------------------------------------------
    def scrub_url(self, url: str) -> str:
        try:
            parts = urlsplit(url)
        except ValueError:
            return self.scrub_text(url)
        netloc = parts.netloc
        if "@" in netloc:
            userinfo, host = netloc.rsplit("@", 1)
            if ":" in userinfo and userinfo.split(":", 1)[1] != REDACTED:
                user = userinfo.split(":", 1)[0]
                netloc = f"{user}:{REDACTED}@{host}"
                self.bump("url_userinfo")
        query = self._scrub_params(parts.query)
        fragment = self._scrub_params(parts.fragment) if "=" in parts.fragment else parts.fragment
        return urlunsplit((parts.scheme, netloc, parts.path, query, fragment))

    def _scrub_params(self, qs: str) -> str:
        if not qs:
            return qs
        pairs = parse_qsl(qs, keep_blank_values=True)
        if not pairs:
            return self.scrub_text(qs)
        cleaned = []
        for k, v in pairs:
            if is_sensitive_name(k, self.extra) and v and v != REDACTED:
                self.bump("url_params")
                v = REDACTED
            else:
                v = self.scrub_text(v)
            cleaned.append((k, v))
        return urlencode(cleaned, safe="[]")

    def scrub_headers(self, headers) -> None:
        for header in headers or []:
            if not isinstance(header, dict):
                continue
            name = str(header.get("name", ""))
            value = header.get("value", "")
            if not isinstance(value, str) or not value:
                continue
            if value.strip() == REDACTED or value.strip().endswith(" " + REDACTED):
                continue
            lowered = name.strip().lower()
            if lowered in COOKIE_HEADERS:
                header["value"] = REDACTED
                self.bump("cookies")
            elif lowered in AUTH_HEADERS:
                scheme = value.split(" ", 1)[0] if " " in value else ""
                header["value"] = f"{scheme} {REDACTED}" if scheme else REDACTED
                self.bump("auth_headers")
            elif is_sensitive_name(name, self.extra):
                header["value"] = REDACTED
                self.bump("sensitive_headers")
            elif lowered in ("location", "referer", "referrer"):
                header["value"] = self.scrub_url(value)
            else:
                header["value"] = self.scrub_text(value)

    def scrub_name_value_list(self, items, category: str) -> None:
        for item in items or []:
            if not isinstance(item, dict):
                continue
            value = item.get("value", "")
            if not isinstance(value, str) or not value or value == REDACTED:
                continue
            if category == "cookies" or is_sensitive_name(item.get("name", ""), self.extra):
                item["value"] = REDACTED
                self.bump(category)
            else:
                item["value"] = self.scrub_text(value)

    def scrub_message(self, msg: dict, is_response: bool) -> None:
        if not isinstance(msg, dict):
            return
        if isinstance(msg.get("url"), str):
            msg["url"] = self.scrub_url(msg["url"])
        if isinstance(msg.get("redirectURL"), str) and msg["redirectURL"]:
            msg["redirectURL"] = self.scrub_url(msg["redirectURL"])
        self.scrub_headers(msg.get("headers"))
        self.scrub_name_value_list(msg.get("cookies"), "cookies")
        self.scrub_name_value_list(msg.get("queryString"), "url_params")

        post = msg.get("postData")
        if isinstance(post, dict):
            self.scrub_name_value_list(post.get("params"), "body_fields")
            if isinstance(post.get("text"), str) and post["text"]:
                if self.strip_bodies:
                    post["text"] = ""
                    self.bump("bodies_stripped")
                else:
                    post["text"] = self.scrub_body_text(post["text"], post.get("mimeType", ""))

        content = msg.get("content")
        if isinstance(content, dict) and isinstance(content.get("text"), str) and content["text"]:
            if self.strip_bodies:
                content["text"] = ""
                if "size" in content:
                    content["size"] = 0
                self.bump("bodies_stripped")
            else:
                content["text"] = self.scrub_body_text(content["text"], content.get("mimeType", ""))


def sanitize_har(data, extra_names=(), strip_bodies=False, redact_emails=False):
    """Return (sanitized_data, counts). Raises ValueError if not a HAR."""
    if not isinstance(data, dict) or not isinstance(data.get("log"), dict):
        raise ValueError("not a HAR file: missing top-level 'log' object")
    entries = data["log"].get("entries")
    if not isinstance(entries, list):
        raise ValueError("not a HAR file: missing 'log.entries' list")
    worker = Sanitizer(extra_names, strip_bodies, redact_emails)
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        worker.scrub_message(entry.get("request") or {}, is_response=False)
        worker.scrub_message(entry.get("response") or {}, is_response=True)
    return data, worker.counts


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Redact cookies, auth headers and tokens from a HAR file, locally.",
        epilog="Example: python3 tool.py capture.har -o capture.sanitized.har",
    )
    parser.add_argument("input", help="HAR file to sanitize, or - for stdin")
    parser.add_argument("-o", "--output", help="write sanitized HAR here (default: stdout)")
    parser.add_argument("--check", action="store_true",
                        help="only report findings; exit 1 if any secret is present")
    parser.add_argument("--strip-bodies", action="store_true",
                        help="remove request/response bodies entirely")
    parser.add_argument("--redact-emails", action="store_true",
                        help="also redact email addresses in remaining text")
    parser.add_argument("--extra-name", action="append", default=[], metavar="NAME",
                        help="extra header/field name to redact (repeatable)")
    args = parser.parse_args(argv)

    try:
        raw = sys.stdin.read() if args.input == "-" else open(args.input, encoding="utf-8").read()
        data = json.loads(raw)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read HAR: {exc}", file=sys.stderr)
        return 2

    try:
        clean, counts = sanitize_har(
            data,
            extra_names=args.extra_name,
            strip_bodies=args.strip_bodies,
            redact_emails=args.redact_emails,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    total = sum(counts.values())
    summary = ", ".join(f"{k}={v}" for k, v in sorted(counts.items())) or "none"
    print(f"har-sanitize: {total} redaction(s): {summary}", file=sys.stderr)

    if args.check:
        return 1 if total else 0
    text = json.dumps(clean, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
