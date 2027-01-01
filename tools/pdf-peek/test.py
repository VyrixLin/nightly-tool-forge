#!/usr/bin/env python3
"""Tests for pdf-peek. Run: python3 test.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tool import peek, format_report  # noqa: E402

PASS = 0


def check(name, cond):
    global PASS
    assert cond, f"FAILED: {name}"
    PASS += 1
    print(f"ok {PASS}: {name}")


def make_pdf(info=b"", extra=b"", pages=2, eofs=1):
    objs = [b"<< /Type /Catalog /Pages 2 0 R " + extra + b" >>",
            b"<< /Type /Pages /Count " + str(pages).encode() + b" /Kids [] >>"]
    for _ in range(pages):
        objs.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >>")
    if info:
        objs.append(b"<< " + info + b" >>")
    body = b"%PDF-1.7\n"
    for i, o in enumerate(objs, 1):
        body += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    body += b"trailer << /Root 1 0 R >>\n"
    body += b"%%EOF\n" * eofs
    return body


SECRET_AUTHOR = "Jane Secretperson"
pdf = make_pdf(info=b"/Title (Internal Draft Plan) /Author (" + SECRET_AUTHOR.encode()
               + b") /Creator (Word) /CreationDate (D:20270101000000Z)")
r = peek(pdf)
check("version parsed", r["pdf_version"] == "1.7")
check("page count from /Count", r["page_count_estimate"] == 2)
check("page objects visible", r["page_objects_visible"] == 2)
check("author field present+nonempty", r["info_fields"]["Author"]["nonempty"])
check("values hidden by default", "values" not in r["info_fields"]["Author"])
check("author flagged", any("Author" in f for f in r["findings"]))
check("title flagged", any("Title" in f for f in r["findings"]))
report = format_report("x.pdf", r)
check("report never prints author value", SECRET_AUTHOR not in report)
check("report never prints title value", "Internal Draft Plan" not in report)
r2 = peek(pdf, show_values=True)
check("show-values reveals", r2["info_fields"]["Author"]["values"] == [SECRET_AUTHOR])

clean = peek(make_pdf())
check("clean pdf no findings", clean["findings"] == [])
check("clean pdf no info", clean["info_fields"] == {})

rich = peek(make_pdf(extra=b"/Metadata 9 0 R /EmbeddedFiles << >> /OpenAction [3 0 R /XYZ] "
                           b"/AcroForm << /Fields [] >>",
                     info=b"/Author ()"))
check("empty author not flagged", not any("Author" in f for f in rich["findings"]))
# /Metadata alone is not /Type /Metadata; add explicit stream dict below
rich2 = peek(make_pdf(extra=b"<< /Type /Metadata /Subtype /XML /Length 4 >> "
                            b"/Type /Filespec /EF << /F 8 0 R >> /S /JavaScript /JS (app.alert()) "
                            b"/Type /Sig /ByteRange [0 100 200 300] /Encrypt 7 0 R /PieceInfo << >>"))
for key in ("xmp_metadata", "embedded_files", "javascript", "signature", "encryption", "private_app_data"):
    check(f"marker {key}", rich2["markers"].get(key, 0) >= 1)
check("js flagged", any("JavaScript" in f for f in rich2["findings"]))
check("embedded flagged", any("embedded" in f for f in rich2["findings"]))

inc = peek(make_pdf(eofs=3))
check("incremental updates counted", inc["incremental_updates_eof_count"] == 3)
check("incremental flagged", any("incremental" in f for f in inc["findings"]))

hexpdf = peek(make_pdf(info=b"/Author <FEFF004A0061006E0065> /Title (A \\(nested\\) title)"))
check("hex utf16 author length", hexpdf["info_fields"]["Author"]["max_length"] == 4)
check("escaped parens parsed", peek(make_pdf(info=b"/Title (A \\(nested\\) title)"),
                                     show_values=True)["info_fields"]["Title"]["values"] == ["A (nested) title"])

try:
    peek(b"not a pdf at all")
    check("non-pdf raises", False)
except ValueError:
    check("non-pdf raises", True)

# CLI behaviour
with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "a.pdf"; p.write_bytes(pdf)
    c = Path(td) / "clean.pdf"; c.write_bytes(make_pdf())
    bad = Path(td) / "bad.pdf"; bad.write_bytes(b"hello")
    tool = str(Path(__file__).parent / "tool.py")
    out = subprocess.run([sys.executable, tool, "--check", str(p)], capture_output=True, text=True)
    check("cli --check flagged exits 1", out.returncode == 1)
    check("cli output hides value", SECRET_AUTHOR not in out.stdout)
    out = subprocess.run([sys.executable, tool, "--check", str(c)], capture_output=True, text=True)
    check("cli --check clean exits 0", out.returncode == 0)
    out = subprocess.run([sys.executable, tool, "--json", str(p)], capture_output=True, text=True)
    data = json.loads(out.stdout)
    check("cli json parses, value hidden", data[0]["info_fields"]["Author"]["nonempty"]
          and SECRET_AUTHOR not in out.stdout)
    out = subprocess.run([sys.executable, tool, str(bad)], capture_output=True, text=True)
    check("cli bad pdf exits 2", out.returncode == 2)
    out = subprocess.run([sys.executable, tool, str(Path(td) / "missing.pdf")],
                         capture_output=True, text=True)
    check("cli missing exits 2", out.returncode == 2)
    sub = Path(td) / "sub"; sub.mkdir(); (sub / "b.pdf").write_bytes(make_pdf())
    scan = Path(td) / "scan"; scan.mkdir()
    (scan / "a.pdf").write_bytes(make_pdf()); (scan / "nested").mkdir()
    (scan / "nested" / "b.pdf").write_bytes(make_pdf())
    out = subprocess.run([sys.executable, tool, str(scan)], capture_output=True, text=True)
    check("cli directory scans pdfs", out.returncode == 0 and "a.pdf" in out.stdout and "b.pdf" in out.stdout)
    out = subprocess.run([sys.executable, tool, "-"], input=pdf, capture_output=True)
    check("cli stdin works", out.returncode == 0 and b"PDF 1.7" in out.stdout)

print(f"\nAll {PASS} checks passed.")
