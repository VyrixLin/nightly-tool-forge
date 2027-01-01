#!/usr/bin/env python3
"""pdf-peek: inspect what a PDF carries before you share it. Local, read-only.

Reports structure only by default: which document-info fields are present
(and how long they are), whether XMP metadata, embedded files, JavaScript,
form fields, annotations, links, signatures or encryption are present, page
count estimates and incremental-update count. Field *values* are never
printed unless you pass --show-values, so the default report is safe to
paste into a ticket or chat.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

INFO_FIELDS = ["Title", "Author", "Subject", "Keywords", "Creator",
               "Producer", "CreationDate", "ModDate", "Trapped"]
# Fields whose mere presence is worth a second look before sharing.
SENSITIVE_FIELDS = {"Title", "Author", "Subject", "Keywords"}

# name -> (regex over raw bytes, human label, is_finding)
MARKERS = {
    "xmp_metadata": (rb"/Type\s*/Metadata\b|/Subtype\s*/XML\b", "XMP metadata stream", True),
    "embedded_files": (rb"/EmbeddedFiles\b|/Type\s*/Filespec\b|/EF\s*<<", "embedded file(s)", True),
    "javascript": (rb"/JavaScript\b|/S\s*/JavaScript\b|/JS\s*[\(<]", "JavaScript action(s)", True),
    "open_action": (rb"/OpenAction\b", "open action (runs on open)", True),
    "additional_actions": (rb"/AA\s*<<", "additional actions (/AA)", True),
    "launch_action": (rb"/S\s*/Launch\b", "launch action", True),
    "acroform": (rb"/AcroForm\b", "form fields (AcroForm)", False),
    "xfa": (rb"/XFA\b", "XFA form data", True),
    "annotations": (rb"/Type\s*/Annot\b|/Annots\s*\[", "annotations/comments", False),
    "uri_links": (rb"/S\s*/URI\b|/URI\s*\(", "URI links", False),
    "signature": (rb"/Type\s*/Sig\b|/ByteRange\s*\[", "digital signature", False),
    "encryption": (rb"/Encrypt\b", "encryption dictionary", False),
    "object_streams": (rb"/Type\s*/ObjStm\b", "compressed object streams (some markers may be hidden)", False),
    "xref_stream": (rb"/Type\s*/XRef\b", "cross-reference stream", False),
    "linearized": (rb"/Linearized\b", "linearized (fast web view)", False),
    "rich_media": (rb"/RichMedia\b|/Type\s*/Movie\b|/Type\s*/Sound\b", "embedded media", True),
    "private_app_data": (rb"/PieceInfo\b", "private application data (/PieceInfo)", True),
}


def _unescape_pdf_string(raw: bytes) -> str:
    out = bytearray()
    i = 0
    while i < len(raw):
        b = raw[i]
        if b == 0x5C and i + 1 < len(raw):  # backslash
            n = raw[i + 1]
            mapping = {ord("n"): 10, ord("r"): 13, ord("t"): 9,
                       ord("b"): 8, ord("f"): 12, ord("("): 40,
                       ord(")"): 41, ord("\\"): 92}
            if n in mapping:
                out.append(mapping[n]); i += 2; continue
            if 0x30 <= n <= 0x37:  # up to 3 octal digits
                j = i + 1; val = 0; count = 0
                while j < len(raw) and count < 3 and 0x30 <= raw[j] <= 0x37:
                    val = val * 8 + (raw[j] - 0x30); j += 1; count += 1
                out.append(val & 0xFF); i = j; continue
            out.append(n); i += 2; continue
        out.append(b); i += 1
    data = bytes(out)
    if data.startswith(b"\xfe\xff"):
        return data[2:].decode("utf-16-be", "replace")
    return data.decode("latin-1", "replace")


def _info_values(data: bytes) -> dict[str, list[str]]:
    """Best-effort extraction of info-dict string values (literal + hex)."""
    values: dict[str, list[str]] = {}
    for field in INFO_FIELDS:
        found: list[str] = []
        # literal string: /Author ( ... ) with nested/escaped parens
        for m in re.finditer(rb"/" + field.encode() + rb"\s*\(", data):
            start = m.end(); depth = 1; i = start
            while i < len(data) and depth:
                c = data[i]
                if c == 0x5C:
                    i += 2; continue
                if c == 0x28:
                    depth += 1
                elif c == 0x29:
                    depth -= 1
                    if depth == 0:
                        break
                i += 1
            if depth == 0:
                found.append(_unescape_pdf_string(data[start:i]))
        # hex string: /Author <FEFF...>
        for m in re.finditer(rb"/" + field.encode() + rb"\s*<([0-9A-Fa-f\s]+)>", data):
            hexs = re.sub(rb"\s+", b"", m.group(1))
            if len(hexs) % 2:
                hexs += b"0"
            try:
                raw = bytes.fromhex(hexs.decode("ascii"))
            except ValueError:
                continue
            if raw.startswith(b"\xfe\xff"):
                found.append(raw[2:].decode("utf-16-be", "replace"))
            else:
                found.append(raw.decode("latin-1", "replace"))
        if found:
            values[field] = found
    return values


def peek(data: bytes, show_values: bool = False) -> dict:
    head = data[:1024]
    m = re.search(rb"%PDF-(\d+\.\d+)", head)
    if not m:
        raise ValueError("not a PDF file (missing %PDF- header in first 1024 bytes)")
    version = m.group(1).decode("ascii")
    eof_count = data.count(b"%%EOF")
    page_objects = len(re.findall(rb"/Type\s*/Page(?![a-zA-Z])", data))
    counts = [int(c) for c in re.findall(rb"/Type\s*/Pages\b[^>]{0,200}?/Count\s+(\d+)", data, re.S)]
    counts += [int(c) for c in re.findall(rb"/Count\s+(\d+)[^>]{0,200}?/Type\s*/Pages\b", data, re.S)]
    page_count = max(counts) if counts else (page_objects or None)

    info_raw = _info_values(data)
    info: dict[str, dict] = {}
    for field, vals in info_raw.items():
        nonempty = [v for v in vals if v.strip()]
        entry = {"present": True, "nonempty": bool(nonempty),
                 "max_length": max((len(v) for v in vals), default=0),
                 "occurrences": len(vals)}
        if show_values:
            entry["values"] = vals
        info[field] = entry

    markers: dict[str, int] = {}
    findings: list[str] = []
    for name, (pattern, label, is_finding) in MARKERS.items():
        n = len(re.findall(pattern, data))
        if n:
            markers[name] = n
            if is_finding:
                findings.append(label)
    for field in sorted(SENSITIVE_FIELDS & set(info)):
        if info[field]["nonempty"]:
            findings.append(f"document info field /{field} is set (value not shown)")
    if eof_count > 1:
        findings.append(f"{eof_count} incremental updates (%%EOF x{eof_count}); "
                        "earlier versions may still contain removed content")

    return {
        "pdf_version": version,
        "bytes": len(data),
        "page_count_estimate": page_count,
        "page_objects_visible": page_objects,
        "incremental_updates_eof_count": eof_count,
        "info_fields": info,
        "markers": markers,
        "findings": findings,
        "values_shown": show_values,
    }


def format_report(name: str, r: dict) -> str:
    lines = [f"{name}: PDF {r['pdf_version']}, {r['bytes']} bytes, "
             f"pages ~{r['page_count_estimate'] if r['page_count_estimate'] is not None else '?'} "
             f"({r['page_objects_visible']} page object(s) visible), "
             f"%%EOF x{r['incremental_updates_eof_count']}"]
    if r["info_fields"]:
        lines.append("  document info fields present"
                     + ("" if r["values_shown"] else " (values hidden; --show-values to reveal)") + ":")
        for field in INFO_FIELDS:
            if field in r["info_fields"]:
                e = r["info_fields"][field]
                line = f"    /{field}: {'set' if e['nonempty'] else 'empty'}, length {e['max_length']}"
                if r["values_shown"]:
                    line += f" = {e['values']!r}"
                lines.append(line)
    else:
        lines.append("  document info fields: none found (may be in compressed object streams)")
    if r["markers"]:
        lines.append("  markers: " + ", ".join(
            f"{k} x{v}" for k, v in sorted(r["markers"].items())))
    if r["findings"]:
        lines.append("  check before sharing:")
        lines += [f"    ! {f}" for f in r["findings"]]
    else:
        lines.append("  check before sharing: nothing flagged")
    return "\n".join(lines)


def collect(paths: list[str]) -> list[tuple[str, bytes]]:
    out: list[tuple[str, bytes]] = []
    for p in paths:
        if p == "-":
            out.append(("<stdin>", sys.stdin.buffer.read()))
            continue
        path = Path(p)
        if path.is_dir():
            for f in sorted(path.rglob("*.pdf")):
                out.append((str(f), f.read_bytes()))
            for f in sorted(path.rglob("*.PDF")):
                out.append((str(f), f.read_bytes()))
        elif path.is_file():
            out.append((str(path), path.read_bytes()))
        else:
            raise FileNotFoundError(p)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Inspect what a PDF carries (info fields, XMP, embedded "
                    "files, JavaScript, signatures) locally before sharing. "
                    "Values are hidden unless --show-values.",
        epilog="Example: python3 tool.py --check contract.pdf")
    ap.add_argument("paths", nargs="+", help="PDF file(s), a directory (recursive *.pdf), or - for stdin")
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if anything is flagged for review before sharing")
    ap.add_argument("--json", action="store_true", help="machine-readable JSON report")
    ap.add_argument("--show-values", action="store_true",
                    help="also print document-info values (off by default so reports are safe to paste)")
    args = ap.parse_args(argv)
    try:
        files = collect(args.paths)
    except (FileNotFoundError, OSError) as e:
        print(f"error: cannot read {e}", file=sys.stderr)
        return 2
    if not files:
        print("error: no PDF files found", file=sys.stderr)
        return 2
    reports = []
    any_findings = False
    for name, data in files:
        try:
            r = peek(data, show_values=args.show_values)
        except ValueError as e:
            print(f"error: {name}: {e}", file=sys.stderr)
            return 2
        r = {"file": name, **r}
        reports.append(r)
        any_findings = any_findings or bool(r["findings"])
    if args.json:
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        print("\n".join(format_report(r["file"], r) for r in reports))
    if args.check and any_findings:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
