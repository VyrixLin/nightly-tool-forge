#!/usr/bin/env python3
"""skill-drift-check: read-only drift audit for agent skill copies.

The same SKILL.md folder often lives in several places at once
(.agents/skills, .claude/skills, .codex/skills, .cursor/skills,
.github/skills). Copies drift, symlinks break, frontmatter names stop
matching folder names, and some skills quietly carry scripts.

This tool only reads. It reports, per skill name, which locations hold
it, whether the copies are byte-identical (SHA-256 prefix), which
locations are missing it, broken symlinks, missing/mismatched
frontmatter, and script/executable files inside the skill. File
contents are never printed.

Examples:
  python3 tool.py .                # scan known skill roots under a project
  python3 tool.py ~                # scan known skill roots under home
  python3 tool.py --check .        # exit 1 if anything drifted
  python3 tool.py --json .         # machine-readable report
  python3 tool.py .claude/skills .agents/skills   # explicit roots
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

KNOWN_ROOTS = [
    (".agents/skills", "agents"),
    (".claude/skills", "claude"),
    (".codex/skills", "codex"),
    (".cursor/skills", "cursor"),
    (".github/skills", "github"),
]
SCRIPT_EXTS = {".sh", ".bash", ".zsh", ".ps1", ".bat", ".cmd", ".exe",
               ".dll", ".so", ".dylib", ".msi", ".apk", ".jar", ".com", ".scr"}
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def frontmatter(text: str) -> dict:
    """Parse the simple key: value frontmatter at the top of SKILL.md."""
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    out = {}
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_-]+)\s*:\s*(.*)$", line.strip())
        if m:
            out[m.group(1).lower()] = m.group(2).strip().strip("\"'")
    return out


def hash_skill(path: Path) -> tuple[str, int, list[str]]:
    """Hash every file under a skill folder. Returns (prefix, files, scripts)."""
    h = hashlib.sha256()
    files = 0
    scripts = []
    for dirpath, dirnames, filenames in os.walk(path, followlinks=True):
        dirnames.sort()
        for fn in sorted(filenames):
            fp = Path(dirpath) / fn
            rel = fp.relative_to(path).as_posix()
            files += 1
            if fp.suffix.lower() in SCRIPT_EXTS or os.access(fp, os.X_OK) and fp.suffix == "":
                if fn != "SKILL.md":
                    scripts.append(rel)
            h.update(rel.encode())
            h.update(b"\0")
            try:
                h.update(fp.read_bytes())
            except OSError:
                h.update(b"<unreadable>")
            h.update(b"\0")
    return h.hexdigest()[:12], files, sorted(scripts)


def inspect_skill(path: Path) -> dict:
    name = path.name
    info = {"name": name, "path": str(path), "issues": []}
    if path.is_symlink():
        info["symlink"] = True
        if not path.exists():
            info["issues"].append("broken symlink")
            info["hash"] = None
            info["files"] = 0
            info["scripts"] = []
            return info
    else:
        info["symlink"] = False
    if not path.is_dir():
        info["issues"].append("not a directory")
        info["hash"] = None
        info["files"] = 0
        info["scripts"] = []
        return info
    skill_md = path / "SKILL.md"
    if not skill_md.is_file():
        info["issues"].append("missing SKILL.md")
    else:
        try:
            fm = frontmatter(skill_md.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            fm = {}
            info["issues"].append("SKILL.md unreadable")
        if not fm.get("name"):
            info["issues"].append("frontmatter has no name")
        elif fm["name"] != name:
            info["issues"].append(
                f"frontmatter name '{fm['name']}' != folder name '{name}'")
        if fm.get("name") and not NAME_RE.match(fm["name"]):
            info["issues"].append("frontmatter name is not lowercase-hyphen (max 64)")
        if not fm.get("description"):
            info["issues"].append("frontmatter has no description")
        elif len(fm["description"]) > 1024:
            info["issues"].append("description longer than 1024 characters")
    digest, files, scripts = hash_skill(path)
    info["hash"] = digest
    info["files"] = files
    info["scripts"] = scripts
    if scripts:
        info["issues"].append(
            f"contains {len(scripts)} script/executable file(s): {', '.join(scripts[:5])}")
    return info


def discover_roots(base: Path) -> list[tuple[str, Path]]:
    """A base is either a skills root itself or a project/home folder."""
    if base.name == "skills" and base.is_dir():
        return [(base.parent.name.lstrip(".") or "skills", base)]
    if (base / "SKILL.md").is_file():
        return [("single", base.parent)]
    roots = []
    for rel, label in KNOWN_ROOTS:
        p = base / rel
        if p.is_dir() or p.is_symlink():
            roots.append((label, p))
    return roots


def audit(bases: list[Path]) -> dict:
    roots: list[tuple[str, Path]] = []
    seen = set()
    for base in bases:
        for label, root in discover_roots(base):
            key = str(root)
            if key in seen:
                continue
            seen.add(key)
            # Disambiguate duplicate labels from different bases.
            if any(l == label for l, _ in roots):
                label = f"{label}@{base.name or base}"
            roots.append((label, root))
    labels = [l for l, _ in roots]
    skills: dict[str, dict[str, dict]] = {}
    for label, root in roots:
        if not root.is_dir():
            continue
        for entry in sorted(root.iterdir(), key=lambda p: p.name):
            if entry.name.startswith("."):
                continue
            if entry.is_dir() or entry.is_symlink():
                skills.setdefault(entry.name, {})[label] = inspect_skill(entry)
    report_skills = []
    problems = 0
    for name in sorted(skills):
        copies = skills[name]
        hashes = {c["hash"] for c in copies.values() if c["hash"]}
        missing = [l for l in labels if l not in copies]
        drifted = len(hashes) > 1
        issues = []
        if drifted:
            issues.append("copies differ (drift)")
        if missing and len(labels) > 1:
            issues.append(f"missing in: {', '.join(missing)}")
        for label, copy in copies.items():
            for issue in copy["issues"]:
                issues.append(f"[{label}] {issue}")
        problems += len(issues)
        report_skills.append({
            "name": name,
            "copies": {l: {"hash": c["hash"], "files": c["files"],
                           "symlink": c["symlink"], "scripts": c["scripts"],
                           "path": c["path"]} for l, c in sorted(copies.items())},
            "missing_in": missing,
            "drifted": drifted,
            "issues": issues,
        })
    return {"roots": [{"label": l, "path": str(p)} for l, p in roots],
            "skills": report_skills,
            "skill_count": len(report_skills),
            "problem_count": problems}


def render(report: dict) -> str:
    lines = []
    if not report["roots"]:
        return "No skill roots found. Pass a project/home folder or a skills directory."
    lines.append("Skill roots:")
    for r in report["roots"]:
        lines.append(f"  {r['label']}: {r['path']}")
    lines.append(f"Skills found: {report['skill_count']}")
    for s in report["skills"]:
        state = "DRIFT" if s["drifted"] else ("issues" if s["issues"] else "ok")
        lines.append(f"\n{s['name']} [{state}]")
        for label, c in s["copies"].items():
            link = " (symlink)" if c["symlink"] else ""
            lines.append(f"  {label}: hash {c['hash']} files {c['files']}{link}")
        if s["missing_in"]:
            lines.append(f"  missing in: {', '.join(s['missing_in'])}")
        for issue in s["issues"]:
            lines.append(f"  ! {issue}")
    lines.append(f"\nProblems: {report['problem_count']}")
    lines.append("Read-only audit: nothing was changed, no file contents shown.")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only drift audit for agent skill copies across "
                    ".agents/.claude/.codex/.cursor/.github skill folders.",
        epilog="Example: python3 tool.py --check .")
    parser.add_argument("paths", nargs="*", default=["."],
                        help="project/home folders or skills directories (default: .)")
    parser.add_argument("--check", action="store_true",
                        help="exit 1 if any drift/missing/broken/problem is found")
    parser.add_argument("--json", action="store_true", help="print JSON report")
    args = parser.parse_args(argv)
    bases = [Path(p).expanduser() for p in args.paths]
    for b in bases:
        if not b.exists():
            print(f"error: path not found: {b}", file=sys.stderr)
            return 2
    report = audit(bases)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render(report))
    if args.check and report["problem_count"] > 0:
        return 1
    if not report["roots"]:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
