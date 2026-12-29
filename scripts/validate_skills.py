#!/usr/bin/env python3
"""Validate all portable skills in personal-skills (Python 3 standard library only).

Checks per <skill>/SKILL.md:
  1. Valid YAML frontmatter with lowercase hyphenated `name` matching folder name
     and non-empty `description`.
  2. No hardcoded host/machine paths (/home/<user>, /workspace/, /Users/) in
     SKILL.md prose (allows /home/agent sandbox microVM path).
  3. Local markdown link targets ([text](path)) outside code blocks/inline code
     resolve on disk.
  4. All Python scripts compile cleanly; authored skills contain zero color emoji
     (and tech-writing plus the elemental decision skills contain zero dingbat symbols).
"""

from __future__ import annotations

import py_compile
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
FM_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
INLINE_CODE_RE = re.compile(r"(`+)(.+?)\1")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
ABS_PATH_RE = re.compile(r"(?:/home/(?!agent\b)[a-zA-Z0-9._-]+|/workspace/|/Users/[a-zA-Z0-9._-]+)")
COLOR_EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\uFE0F\u200D]")
ANY_SYMBOL_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]")
STRICT_PLAIN_TEXT_SKILLS = {
    "tech-writing",
    "design-principles",
    "project-goals",
    "empirical-research",
    "grounded-investigation",
}


def parse_frontmatter(text: str):
    m = FM_RE.match(text)
    if not m:
        return None
    fm = m.group(1)
    name_m = re.search(r"^name:\s*(.+)$", fm, re.M)
    desc_m = re.search(r"^description:\s*(.+)$", fm, re.M)
    name = name_m.group(1).strip().strip("\"'") if name_m else ""
    desc = desc_m.group(1).strip() if desc_m else ""
    return name, desc


def strip_code(text: str) -> str:
    out = []
    in_fence = False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(INLINE_CODE_RE.sub("", line))
    return "\n".join(out)


def main() -> int:
    errors = []
    skill_dirs = sorted(p.parent for p in REPO_ROOT.glob("*/SKILL.md") if p.parent.name != ".git")
    if not skill_dirs:
        print("FAIL: no skills found", file=sys.stderr)
        return 1

    for sdir in skill_dirs:
        sfile = sdir / "SKILL.md"
        text = sfile.read_text(encoding="utf-8")
        parsed = parse_frontmatter(text)
        if parsed is None:
            errors.append(f"{sfile.relative_to(REPO_ROOT)}: missing YAML frontmatter")
            continue
        name, desc = parsed
        if name != sdir.name:
            errors.append(f"{sfile.relative_to(REPO_ROOT)}: frontmatter name '{name}' != dir '{sdir.name}'")
        if not NAME_RE.match(name):
            errors.append(f"{sfile.relative_to(REPO_ROOT)}: invalid skill name '{name}'")
        if not desc:
            errors.append(f"{sfile.relative_to(REPO_ROOT)}: empty description")

        prose = strip_code(text)
        for m in ABS_PATH_RE.finditer(prose):
            errors.append(f"{sfile.relative_to(REPO_ROOT)}: hardcoded machine path '{m.group()}'")

        for m in LINK_RE.finditer(prose):
            raw_target = m.group(1).strip().split()[0]
            if not raw_target or raw_target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target = raw_target.split("#", 1)[0]
            if not (sdir / target).exists():
                errors.append(f"{sfile.relative_to(REPO_ROOT)}: broken link '{raw_target}'")

        if sdir.name in STRICT_PLAIN_TEXT_SKILLS:
            for md in sdir.rglob("*.md"):
                if ANY_SYMBOL_RE.search(md.read_text(encoding="utf-8")):
                    errors.append(f"{md.relative_to(REPO_ROOT)}: contains emoji/symbol")
        elif sdir.name == "homework-review":
            for md in sdir.rglob("*.md"):
                if COLOR_EMOJI_RE.search(md.read_text(encoding="utf-8")):
                    errors.append(f"{md.relative_to(REPO_ROOT)}: contains color emoji")

        for py in sdir.rglob("*.py"):
            try:
                py_compile.compile(str(py), doraise=True)
            except py_compile.PyCompileError as e:
                errors.append(f"{py.relative_to(REPO_ROOT)}: syntax error: {e}")

    for py in (REPO_ROOT / "scripts").glob("*.py"):
        try:
            py_compile.compile(str(py), doraise=True)
        except py_compile.PyCompileError as e:
            errors.append(f"{py.relative_to(REPO_ROOT)}: syntax error: {e}")

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"FAILED: {len(errors)} issue(s) across {len(skill_dirs)} skills", file=sys.stderr)
        return 1

    print(f"OK: {len(skill_dirs)} portable skills validated")
    for sdir in skill_dirs:
        print(f"  - {sdir.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
