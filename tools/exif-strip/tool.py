#!/usr/bin/env python3
"""exif-strip: losslessly strip photo metadata (EXIF/GPS/XMP/IPTC/text) locally.

JPEG: drops APP1 (EXIF/XMP), APP13 (IPTC/Photoshop) and COM segments,
keeps APP0/APP2-ICC and copies the compressed scan data byte for byte.
PNG: drops eXIf, tEXt, zTXt, iTXt and tIME chunks, keeps pixel chunks
(IDAT) and colour chunks (iCCP, gAMA, ...) untouched.
No re-encoding, no network, no dependencies.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

JPEG_DROP = {0xE1: "APP1", 0xED: "APP13", 0xFE: "COM"}
PNG_DROP = {b"eXIf", b"tEXt", b"zTXt", b"iTXt", b"tIME"}
PNG_SIG = b"\x89PNG\r\n\x1a\n"


class StripError(ValueError):
    pass


def _jpeg_orientation(app1: bytes) -> int | None:
    """Read EXIF Orientation (tag 0x0112) from an APP1 payload, if present."""
    if not app1.startswith(b"Exif\x00\x00"):
        return None
    tiff = app1[6:]
    if len(tiff) < 8:
        return None
    endian = "<" if tiff[:2] == b"II" else ">" if tiff[:2] == b"MM" else None
    if endian is None:
        return None
    try:
        ifd_off = struct.unpack_from(endian + "I", tiff, 4)[0]
        count = struct.unpack_from(endian + "H", tiff, ifd_off)[0]
        for i in range(count):
            entry = ifd_off + 2 + i * 12
            tag, _typ, _cnt = struct.unpack_from(endian + "HHI", tiff, entry)
            if tag == 0x0112:
                return struct.unpack_from(endian + "H", tiff, entry + 8)[0]
    except (struct.error, IndexError):
        return None
    return None


def strip_jpeg(data: bytes) -> tuple[bytes, list[dict], list[str]]:
    if not data.startswith(b"\xff\xd8"):
        raise StripError("not a JPEG file (missing SOI marker)")
    out = bytearray(b"\xff\xd8")
    removed: list[dict] = []
    warnings: list[str] = []
    pos = 2
    while pos < len(data):
        if data[pos] != 0xFF:
            raise StripError(f"corrupt JPEG: expected marker at offset {pos}")
        marker = data[pos + 1] if pos + 1 < len(data) else None
        if marker is None:
            raise StripError("truncated JPEG")
        if marker == 0xDA:  # SOS: rest is compressed scan data, copy verbatim
            out += data[pos:]
            return bytes(out), removed, warnings
        if marker == 0xD9:  # EOI without scan data
            out += data[pos:pos + 2]
            return bytes(out), removed, warnings
        if 0xD0 <= marker <= 0xD7 or marker == 0x01:  # standalone markers
            out += data[pos:pos + 2]
            pos += 2
            continue
        if pos + 4 > len(data):
            raise StripError("truncated JPEG segment header")
        seg_len = struct.unpack_from(">H", data, pos + 2)[0]
        if seg_len < 2 or pos + 2 + seg_len > len(data):
            raise StripError("corrupt JPEG segment length")
        payload = data[pos + 4:pos + 2 + seg_len]
        if marker in JPEG_DROP:
            kind = JPEG_DROP[marker]
            detail = ""
            if marker == 0xE1 and payload.startswith(b"Exif\x00\x00"):
                detail = "EXIF"
                orient = _jpeg_orientation(payload)
                if orient not in (None, 1):
                    warnings.append(
                        f"EXIF orientation was {orient}; after stripping some "
                        "viewers may show this photo rotated — rotate the pixels "
                        "first if it looks sideways")
            elif marker == 0xE1 and b"xmp" in payload[:64].lower():
                detail = "XMP"
            removed.append({"segment": kind, "detail": detail,
                            "bytes": 2 + seg_len})
        else:
            out += data[pos:pos + 2 + seg_len]
        pos += 2 + seg_len
    raise StripError("truncated JPEG: no scan data (SOS) found")


def strip_png(data: bytes) -> tuple[bytes, list[dict], list[str]]:
    if not data.startswith(PNG_SIG):
        raise StripError("not a PNG file (missing signature)")
    out = bytearray(PNG_SIG)
    removed: list[dict] = []
    pos = len(PNG_SIG)
    seen_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            raise StripError("truncated PNG chunk header")
        length = struct.unpack_from(">I", data, pos)[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 12 + length
        if end > len(data):
            raise StripError(f"truncated PNG chunk {ctype!r}")
        if ctype in PNG_DROP:
            removed.append({"segment": ctype.decode("ascii"), "detail": "",
                            "bytes": 12 + length})
        else:
            out += data[pos:end]
        pos = end
        if ctype == b"IEND":
            seen_iend = True
            break
    if not seen_iend:
        raise StripError("truncated PNG: no IEND chunk")
    return bytes(out), removed, []


def strip_bytes(data: bytes) -> tuple[str, bytes, list[dict], list[str]]:
    if data.startswith(b"\xff\xd8"):
        clean, removed, warnings = strip_jpeg(data)
        return "jpeg", clean, removed, warnings
    if data.startswith(PNG_SIG):
        clean, removed, warnings = strip_png(data)
        return "png", clean, removed, warnings
    raise StripError("unsupported format (only JPEG and PNG; HEIC/WebP not supported)")


def collect(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            files += sorted(q for q in p.rglob("*")
                            if q.suffix.lower() in {".jpg", ".jpeg", ".png"})
        elif p.is_file():
            files.append(p)
        else:
            raise StripError(f"no such file or directory: {raw}")
    return files


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Losslessly strip EXIF/GPS/XMP/IPTC/text metadata from "
                    "JPEG/PNG photos, locally, without re-encoding pixels.",
        epilog="Examples:\n"
               "  python3 tool.py photo.jpg            # writes photo.clean.jpg\n"
               "  python3 tool.py --check photos/      # report only, exit 1 if metadata found\n"
               "  python3 tool.py --out-dir clean/ a.jpg b.png\n"
               "  python3 tool.py --in-place photo.jpg # overwrite original (explicit)",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="JPEG/PNG files or directories (recursive)")
    ap.add_argument("--check", action="store_true",
                    help="report metadata only, write nothing; exit 1 if any found")
    ap.add_argument("--out-dir", metavar="DIR", help="write cleaned copies into DIR")
    ap.add_argument("--in-place", action="store_true",
                    help="overwrite originals instead of writing .clean copies")
    ap.add_argument("--json", action="store_true", help="machine-readable report")
    args = ap.parse_args(argv)
    if args.check and (args.out_dir or args.in_place):
        ap.error("--check cannot be combined with --out-dir/--in-place")
    if args.out_dir and args.in_place:
        ap.error("--out-dir and --in-place are mutually exclusive")

    try:
        files = collect(args.paths)
    except StripError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if not files:
        print("error: no JPEG/PNG files found", file=sys.stderr)
        return 2

    report = []
    any_metadata = False
    had_error = False
    for path in files:
        entry: dict = {"file": str(path)}
        try:
            data = path.read_bytes()
            fmt, clean, removed, warnings = strip_bytes(data)
            # Verify: re-scanning the cleaned bytes must find nothing left.
            _f, _c, leftover, _w = strip_bytes(clean)
            assert not leftover, "metadata remained after stripping"
            entry.update(format=fmt, removed=removed,
                         bytes_removed=sum(r["bytes"] for r in removed),
                         warnings=warnings)
            if removed:
                any_metadata = True
            if not args.check:
                if args.in_place:
                    dest = path
                elif args.out_dir:
                    dest = Path(args.out_dir) / path.name
                    dest.parent.mkdir(parents=True, exist_ok=True)
                else:
                    dest = path.with_name(path.stem + ".clean" + path.suffix)
                dest.write_bytes(clean)
                entry["output"] = str(dest)
        except (StripError, OSError, AssertionError) as exc:
            entry["error"] = str(exc)
            had_error = True
        report.append(entry)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for e in report:
            if "error" in e:
                print(f"{e['file']}: ERROR {e['error']}")
                continue
            if e["removed"]:
                parts = ", ".join(
                    f"{r['segment']}{(' (' + r['detail'] + ')') if r['detail'] else ''} {r['bytes']}B"
                    for r in e["removed"])
                verb = "found" if args.check else "removed"
                print(f"{e['file']}: {verb} {parts} (total {e['bytes_removed']}B)"
                      + (f" -> {e['output']}" if "output" in e else ""))
            else:
                print(f"{e['file']}: no metadata segments found"
                      + (f" -> {e['output']}" if "output" in e else ""))
            for w in e["warnings"]:
                print(f"  warning: {w}")

    if had_error:
        return 2
    if args.check and any_metadata:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
