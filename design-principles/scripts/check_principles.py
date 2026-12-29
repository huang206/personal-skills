#!/usr/bin/env python3
"""Validate a project's PRINCIPLES.md (Python 3 standard library only).

Usage:
    python3 check_principles.py [path] [--strict]

When `path` is a directory (default: `.`), checks `docs/PRINCIPLES.md` first,
then `PRINCIPLES.md`. Pass an explicit `.md` file path to validate it directly.

Exit codes:
    0  OK (or warnings only without --strict)
    1  Errors found (or warnings found with --strict)
    2  Target file not found or invalid arguments
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

AGREED_HEAD_RE = re.compile(r"^##\s+(P\d+)\.\s*(.+)$")
PROPOSED_HEAD_RE = re.compile(r"^###\s+(P\d+)\.\s*(.+)$")
H2_RE = re.compile(r"^##\s+(.+)$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
FIELD_RE_TEMPLATE = r"^(?:-\s+)?\*\*{field}:\*\*\s*(.*)$"

REQUIRED_FIELDS = ("Rule", "Why", "Seen in")
PLACEHOLDER_RE = re.compile(
    r"(?:\bTODO\b|\bTBD\b|\bFIXME\b|<owner>|<YYYY-MM-DD>|<situation|<short\b|<commit\b|\[待补充)",
    re.IGNORECASE,
)
TRADEOFF_RE = re.compile(
    r"(?:\bwhen\b|\bover\b|instead of|rather than|\bvs\.?\b|\bprefer\b|\bchoose\b|当|优先|而非|宁可)",
    re.IGNORECASE,
)
VAGUE_PHRASES = (
    "write clean code",
    "high quality",
    "best practices",
    "delightful experience",
    "seamless",
    "world-class",
    "robust and scalable",
)


def resolve_target(raw_path: str) -> Path | None:
    p = Path(raw_path)
    if p.is_file():
        return p
    if p.is_dir():
        for rel in (Path("docs") / "PRINCIPLES.md", Path("PRINCIPLES.md")):
            cand = p / rel
            if cand.is_file():
                return cand
    return None


def strip_fences(text: str) -> list[str]:
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return out


def extract_field(body_lines: list[str], field: str) -> str:
    pat = re.compile(FIELD_RE_TEMPLATE.format(field=re.escape(field)), re.IGNORECASE)
    for line in body_lines:
        m = pat.match(line.strip())
        if m:
            return m.group(1).strip()
    return ""


def parse_principles(lines: list[str]) -> tuple[list[dict], list[dict], set[str]]:
    agreed: list[dict] = []
    proposed: list[dict] = []
    h2_titles: set[str] = set()
    in_proposed = False
    current: dict | None = None

    def flush() -> None:
        nonlocal current
        if current is None:
            return
        if current["section"] == "proposed":
            proposed.append(current)
        else:
            agreed.append(current)
        current = None

    for line in lines:
        m_agreed = AGREED_HEAD_RE.match(line)
        if m_agreed:
            flush()
            in_proposed = False
            current = {
                "id": m_agreed.group(1),
                "title": m_agreed.group(2).strip(),
                "section": "agreed",
                "body": [],
            }
            continue

        m_h2 = H2_RE.match(line)
        if m_h2:
            flush()
            title = m_h2.group(1).strip().lower()
            h2_titles.add(title)
            in_proposed = title.startswith("proposed")
            continue

        if in_proposed:
            m_prop = PROPOSED_HEAD_RE.match(line)
            if m_prop:
                flush()
                current = {
                    "id": m_prop.group(1),
                    "title": m_prop.group(2).strip(),
                    "section": "proposed",
                    "body": [],
                }
                continue

        if current is not None:
            current["body"].append(line)

    flush()
    return agreed, proposed, h2_titles


def check_file(path: Path) -> tuple[list[str], list[str], int, int]:
    text = path.read_text(encoding="utf-8")
    raw_lines = text.splitlines()
    lines = strip_fences(text)
    agreed, proposed, h2_titles = parse_principles(lines)
    errors: list[str] = []
    warnings: list[str] = []

    if not agreed and not proposed:
        errors.append(f"{path.name}: no principles found (expected '## P1. Title' or '### P1. Title' under '## Proposed')")

    seen_ids: dict[str, str] = {}
    for entry in agreed + proposed:
        pid = entry["id"]
        label = f"{pid} ({entry['section']})"
        if pid in seen_ids:
            errors.append(f"{path.name}: duplicate principle ID '{pid}' in {seen_ids[pid]} and {entry['section']}")
        else:
            seen_ids[pid] = entry["section"]

        for field in REQUIRED_FIELDS:
            val = extract_field(entry["body"], field)
            if not val:
                errors.append(f"{path.name} [{label}]: missing '**{field}:**'")

        rule_val = extract_field(entry["body"], "Rule")
        if rule_val and not TRADEOFF_RE.search(rule_val):
            warnings.append(f"{path.name} [{label}]: Rule lacks tradeoff wording (when/over/rather than/prefer/choose)")

        body_lower = " ".join(entry["body"]).lower()
        for phrase in VAGUE_PHRASES:
            if phrase in body_lower:
                warnings.append(f"{path.name} [{label}]: vague phrase '{phrase}' may not rule anything out")

    non_fence_text = "\n".join(lines)
    for m in PLACEHOLDER_RE.finditer(non_fence_text):
        errors.append(f"{path.name}: unfilled placeholder '{m.group(0)}'")

    if not agreed and proposed:
        warnings.append(f"{path.name}: draft-only file (0 agreed principles, {len(proposed)} proposed)")
    elif agreed and not (3 <= len(agreed) <= 9):
        warnings.append(f"{path.name}: {len(agreed)} agreed principles; recommended range is 3-9")

    if len(raw_lines) > 120:
        warnings.append(f"{path.name}: {len(raw_lines)} lines; keep concise (<= 120 lines)")

    has_alone = any(t.startswith("agents may decide alone") for t in h2_titles)
    has_ask = any(t.startswith("ask first") for t in h2_titles)
    if has_alone and not has_ask:
        warnings.append(f"{path.name}: '## Agents may decide alone' is present without '## Ask first'")

    return errors, warnings, len(agreed), len(proposed)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate docs/PRINCIPLES.md or PRINCIPLES.md")
    parser.add_argument("path", nargs="?", default=".", help="Project root directory or explicit PRINCIPLES.md path")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on warnings as well as errors")
    args = parser.parse_args()

    target = resolve_target(args.path)
    if target is None:
        print(f"ERROR: PRINCIPLES.md not found at '{args.path}' (checked docs/PRINCIPLES.md and PRINCIPLES.md)", file=sys.stderr)
        return 2

    errors, warnings, n_agreed, n_proposed = check_file(target)
    for err in errors:
        print(f"ERROR: {err}", file=sys.stderr)
    for warn in warnings:
        print(f"WARNING: {warn}", file=sys.stderr)

    print(f"Checked {target}: {n_agreed} agreed, {n_proposed} proposed, {len(errors)} error(s), {len(warnings)} warning(s)")
    if errors or (args.strict and warnings):
        print("FAIL", file=sys.stderr)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
