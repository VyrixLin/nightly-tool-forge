#!/usr/bin/env python3
"""Self-contained tests for paste-redact. Fake values only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tool import redact, restore, _cn_id_ok, _hkid_ok  # noqa: E402

failures = []


def check(name, cond):
    print(("ok  " if cond else "FAIL"), name)
    if not cond:
        failures.append(name)


# Build fake secrets dynamically so no real-looking secret sits in the repo.
fake_key = "sk-" + "a" * 24
fake_gh = "gh" + "p_" + "b" * 24
jwt = "eyJ" + "a" * 10 + "." + "b" * 10 + "." + "c" * 10

# Valid CN ID: compute the check digit for a fake body.
body = "11010119900101123"
weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
cn_id = body + "10X98765432"[sum(int(a) * b for a, b in zip(body, weights)) % 11]
check("cn id checksum helper", _cn_id_ok(cn_id) and not _cn_id_ok(body + "0" if cn_id[-1] != "0" else body + "1"))

# Valid HKID: compute check character for a fake body.
letters, digits = "A", "123456"
vals = [36, ord("A") - 55] + [int(c) for c in digits]
expect = (11 - sum(v * w for v, w in zip(vals, range(9, 1, -1))) % 11) % 11
hkid = f"{letters}{digits}({'A' if expect == 10 else expect})"
check("hkid checksum helper", _hkid_ok(hkid))

text = (
    f"user alice@example.com again alice@example.com phone 13800138000 hk +852 9123 4567\n"
    f"key={fake_key} gh={fake_gh} auth Bearer {jwt}\n"
    f"card 4111 1111 1111 1111 id {cn_id} hkid {hkid} ip 192.168.1.10\n"
    f"db postgres://admin:hunter2pass@db.internal:5432/app 客户甲的订单\n"
    f"order 1234567890123 should stay (not Luhn / not a phone)\n"
)
clean, mapping, counts = redact(text, ["客户甲"])
for leaked in ["alice@example.com", "13800138000", "9123", fake_key, fake_gh, jwt,
               "4111", cn_id, hkid, "192.168.1.10", "hunter2pass", "客户甲"]:
    check(f"redacts {leaked[:18]}", leaked not in clean)
check("same value same placeholder", clean.count("[EMAIL_1]") == 2)
check("non-sensitive order number kept", "1234567890123" in clean)
check("counts reported", counts.get("EMAIL") == 2 and counts.get("API_KEY") == 2)
check("restore round-trip", restore(clean, mapping) == text)

blocked, bmap, _ = redact("mail a@b.co", [], style="block")
check("block style", "a@b.co" not in blocked and bmap == {})

plain, _, pcounts = redact("hello world, nothing sensitive", [])
check("clean text untouched", plain.startswith("hello") and pcounts == {})

print("ALL PASS" if not failures else f"{len(failures)} FAILURES")
raise SystemExit(1 if failures else 0)
