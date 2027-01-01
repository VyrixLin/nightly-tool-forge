#!/usr/bin/env python3
"""Tests for skill-drift-check. Run: python3 test.py"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "tool.py"
PASS = 0


def check(cond, label):
    global PASS
    assert cond, label
    PASS += 1
    print(f"ok {PASS}: {label}")


def run(*args):
    return subprocess.run([sys.executable, str(TOOL), *args],
                          capture_output=True, text=True)


def skill(root: Path, name: str, body="Do the thing.", fm_name=None, extra=None):
    d = root / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(
        f"---\nname: {fm_name or name}\ndescription: A demo skill.\n---\n{body}\n")
    if extra:
        for rel, content in extra.items():
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content)
    return d


with tempfile.TemporaryDirectory() as td:
    base = Path(td)
    agents = base / ".agents" / "skills"
    claude = base / ".claude" / "skills"
    skill(agents, "alpha")
    skill(claude, "alpha")                      # identical copy
    skill(agents, "beta", body="Version one.")
    skill(claude, "beta", body="Version two.")  # drifted copy
    skill(agents, "gamma")                      # missing in claude
    skill(claude, "delta", fm_name="other-name")  # name mismatch, missing in agents
    skill(agents, "epsilon", extra={"scripts/run.sh": "echo hi\n"})
    skill(claude, "epsilon", extra={"scripts/run.sh": "echo hi\n"})
    (claude / "zeta").mkdir(parents=True)        # missing SKILL.md
    secret_body = "SECRET-CONTENT-DO-NOT-PRINT"
    skill(agents, "eta", body=secret_body)
    skill(claude, "eta", body=secret_body)

    r = run(str(base))
    check(r.returncode == 0, "plain run exits 0")
    check("alpha [ok]" in r.stdout, "identical copies are ok")
    check("beta [DRIFT]" in r.stdout, "drifted copies flagged")
    check("missing in: claude" in r.stdout, "gamma missing in claude reported")
    check("frontmatter name 'other-name' != folder name 'delta'" in r.stdout,
          "name mismatch reported")
    check("script/executable" in r.stdout and "scripts/run.sh" in r.stdout,
          "script files inside a skill are flagged")
    check("missing SKILL.md" in r.stdout, "missing SKILL.md reported")
    check(secret_body not in r.stdout, "file contents are never printed")

    r = run("--check", str(base))
    check(r.returncode == 1, "--check exits 1 when problems exist")

    r = run("--json", str(base))
    data = json.loads(r.stdout)
    check(data["skill_count"] == 7, "json counts 7 skills")
    beta = [s for s in data["skills"] if s["name"] == "beta"][0]
    check(beta["drifted"] is True, "json marks beta drifted")
    check(beta["copies"]["agents"]["hash"] != beta["copies"]["claude"]["hash"],
          "json hashes differ for drifted copies")
    check(data["problem_count"] > 0, "json problem_count positive")

    # Clean tree: --check passes.
    clean = base / "clean"
    skill(clean / ".agents" / "skills", "alpha")
    skill(clean / ".claude" / "skills", "alpha")
    r = run("--check", str(clean))
    check(r.returncode == 0 and "Problems: 0" in r.stdout, "clean tree passes --check")

    # Explicit roots and symlink handling.
    linkbase = base / "links"
    real = skill(linkbase / ".agents" / "skills", "alpha")
    (linkbase / ".claude" / "skills").mkdir(parents=True)
    os.symlink(real, linkbase / ".claude" / "skills" / "alpha")
    os.symlink(linkbase / "nowhere", linkbase / ".claude" / "skills" / "broken-one")
    r = run(str(linkbase / ".agents" / "skills"), str(linkbase / ".claude" / "skills"))
    check("(symlink)" in r.stdout, "symlinked copy marked")
    check("broken symlink" in r.stdout, "broken symlink reported")
    check("alpha [ok]" in r.stdout or "alpha [issues]" in r.stdout,
          "symlinked identical copy not drifted")

    r = run(str(base / "does-not-exist"))
    check(r.returncode == 2, "missing path exits 2")
    empty = base / "empty"
    empty.mkdir()
    r = run(str(empty))
    check(r.returncode == 2 and "No skill roots found" in r.stdout,
          "folder without skill roots exits 2 with explanation")

print(f"\n{PASS} tests passed")
