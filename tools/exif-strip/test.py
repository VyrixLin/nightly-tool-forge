#!/usr/bin/env python3
"""Tests for exif-strip using synthetic JPEG/PNG bytes (no fixtures needed)."""
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tool import StripError, strip_bytes  # noqa: E402

PASS = 0


def check(name, cond):
    global PASS
    assert cond, f"FAILED: {name}"
    PASS += 1
    print(f"ok {PASS}: {name}")


def seg(marker, payload):
    return b"\xff" + bytes([marker]) + struct.pack(">H", len(payload) + 2) + payload


def exif_app1(orientation=1):
    # Minimal little-endian TIFF: IFD0 with one Orientation entry.
    tiff = b"II*\x00" + struct.pack("<I", 8)
    tiff += struct.pack("<H", 1)
    tiff += struct.pack("<HHI", 0x0112, 3, 1) + struct.pack("<HH", orientation, 0)
    tiff += struct.pack("<I", 0)
    return seg(0xE1, b"Exif\x00\x00" + tiff + b"GPSDATA-SECRET")


SCAN = b"\xff\xda" + struct.pack(">H", 8) + b"\x01\x01\x00\x00\x3f\x00" + b"\x11\x22\xff\x00\x33\xff\xd9"
ICC = seg(0xE2, b"ICC_PROFILE\x00\x01\x01profilebytes")
JPEG = (b"\xff\xd8" + seg(0xE0, b"JFIF\x00\x01\x01") + exif_app1(6)
        + seg(0xE1, b"http://ns.adobe.com/xap/1.0/\x00<x:xmpmeta>secret</x:xmpmeta>")
        + seg(0xED, b"Photoshop 3.0\x00iptc-secret") + seg(0xFE, b"a comment")
        + ICC + seg(0xDB, b"\x00" * 64) + SCAN)

fmt, clean, removed, warnings = strip_bytes(JPEG)
check("jpeg format detected", fmt == "jpeg")
check("EXIF/XMP/IPTC/COM all removed", len(removed) == 4)
check("no secret bytes remain", b"SECRET" not in clean and b"secret" not in clean
      and b"a comment" not in clean)
check("ICC profile kept", b"ICC_PROFILE" in clean)
check("JFIF APP0 kept", b"JFIF" in clean)
check("scan data byte-identical", clean.endswith(SCAN))
check("orientation 6 warning raised", any("orientation was 6" in w for w in warnings))
check("re-scan of cleaned jpeg finds nothing", strip_bytes(clean)[2] == [])

_fmt, clean1, _r, warn1 = strip_bytes(b"\xff\xd8" + exif_app1(1) + SCAN)
check("orientation 1 gives no warning", warn1 == [])


def chunk(ctype, payload):
    return (struct.pack(">I", len(payload)) + ctype + payload
            + struct.pack(">I", zlib.crc32(ctype + payload) & 0xFFFFFFFF))


IHDR = chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
IDAT = chunk(b"IDAT", zlib.compress(b"\x00\xff\x00\x00"))
PNG = (b"\x89PNG\r\n\x1a\n" + IHDR + chunk(b"eXIf", b"II*\x00gps-secret")
       + chunk(b"tEXt", b"Author\x00Someone") + chunk(b"zTXt", b"Comment\x00\x00xyz")
       + chunk(b"iTXt", b"XML:com.adobe.xmp\x00\x00\x00\x00\x00<xmp/>")
       + chunk(b"tIME", struct.pack(">HBBBBB", 2026, 12, 29, 1, 30, 0))
       + chunk(b"iCCP", b"icc\x00\x00profile") + IDAT + chunk(b"IEND", b""))

fmt, clean, removed, _w = strip_bytes(PNG)
check("png format detected", fmt == "png")
check("eXIf/tEXt/zTXt/iTXt/tIME removed", len(removed) == 5)
check("no author/gps text remains", b"Someone" not in clean and b"gps-secret" not in clean)
check("IDAT pixel chunk byte-identical", IDAT in clean)
check("iCCP kept", b"iCCP" in clean)
check("re-scan of cleaned png finds nothing", strip_bytes(clean)[2] == [])

for bad, name in [(b"GIF89a....", "gif rejected"),
                  (b"\xff\xd8\xff\xe1\x00\x10short", "truncated jpeg rejected"),
                  (b"\x89PNG\r\n\x1a\n" + IHDR, "png without IEND rejected")]:
    try:
        strip_bytes(bad)
        check(name, False)
    except StripError:
        check(name, True)

# CLI behaviour
tool = str(Path(__file__).parent / "tool.py")
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    (td / "a.jpg").write_bytes(JPEG)
    (td / "b.png").write_bytes(PNG)
    r = subprocess.run([sys.executable, tool, "--check", str(td)],
                       capture_output=True, text=True)
    check("--check exits 1 when metadata present", r.returncode == 1)
    check("--check writes nothing", not list(td.glob("*.clean.*")))
    r = subprocess.run([sys.executable, tool, str(td)], capture_output=True, text=True)
    check("batch strip exits 0", r.returncode == 0)
    check(".clean copies written, originals untouched",
          (td / "a.clean.jpg").exists() and (td / "a.jpg").read_bytes() == JPEG)
    r = subprocess.run([sys.executable, tool, "--check", str(td / "a.clean.jpg")],
                       capture_output=True, text=True)
    check("--check on cleaned file exits 0", r.returncode == 0)
    r = subprocess.run([sys.executable, tool, "--json", "--check", str(td / "b.png")],
                       capture_output=True, text=True)
    check("--json report parses", '"bytes_removed"' in r.stdout and r.returncode == 1)
    r = subprocess.run([sys.executable, tool, str(td / "missing.jpg")],
                       capture_output=True, text=True)
    check("missing file exits 2", r.returncode == 2)

print(f"\nAll {PASS} tests passed.")
