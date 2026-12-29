#!/usr/bin/env python3
"""Validate docs/research/*.md empirical research notes (stdlib only).

Usage:
    python3 check_research.py [path] [--strict]

Path resolution:
    - Explicit `.md` file: validate that file.
    - Directory containing `docs/research/`: validate `*.md` inside it.
    - Any other directory: validate `*.md` directly inside it.
    Skips README.md, index.md, and TEMPLATE.md in directory mode.

Exit codes:
    0  OK (or warnings only without --strict)
    1  Errors found (or warnings found with --strict)
    2  Path not found or no research notes found
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

FENCE_RE = re.compile(r"^\s*(```|~~~)")
H2_RE = re.compile(r"^##\s+(.+)$")
DATE_NAME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-.+\.md$")
FIELD_RE_TEMPLATE = r"^(?:-\s+)?\*\*{field}:\*\*\s*(.*)$"
EVIDENCE_TAG_RE = re.compile(r"\[(measured|read|inferred)\]", re.IGNORECASE)

SKIP_NAMES = {"readme.md", "index.md", "template.md"}
VALID_VERDICTS = ("adopt", "adapt", "reject", "ask")
VALID_CONFIDENCE = ("high", "medium", "low")
REQUIRED_SECTIONS = (
    "claim",
    "pre-registered thresholds",
    "evidence",
    "counter-challenge",
    "verdict and reversal condition",
)
PLACEHOLDER_RE = re.compile(
    r"(?:\bTODO\b|\bTBD\b|\bFIXME\b|<adopt\b|<YYYY-MM-DD>|<short\b|<git-sha|\[待补充)",
    re.IGNORECASE,
)


def resolve_notes(raw_path: str) -> list[Path] | None:
    p = Path(raw_path)
    if not p.exists():
        return None
    if p.is_file():
        return [p]
    research_dir = p / "docs" / "research"
    target_dir = research_dir if research_dir.is_dir() else p
    notes = sorted(
        f for f in target_dir.glob("*.md")
        if f.is_file() and f.name.lower() not in SKIP_NAMES
    )
    return notes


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


def extract_field(lines: list[str], field: str) -> str:
    pat = re.compile(FIELD_RE_TEMPLATE.format(field=re.escape(field)), re.IGNORECASE)
    for line in lines:
        m = pat.match(line.strip())
        if m:
            return m.group(1).strip()
    return ""


def parse_sections(lines: list[str]) -> dict[str, list[str]]:
    secs: dict[str, list[str]] = {}
    current: str | None = None
    for line in lines:
        m = H2_RE.match(line)
        if m:
            current = m.group(1).strip().lower()
            secs.setdefault(current, [])
            continue
        if current is not None:
            secs[current].append(line)
    return secs


def check_note(path: Path) -> tuple[list[str], list[str], str]:
    text = path.read_text(encoding="utf-8")
    lines = strip_fences(text)
    secs = parse_sections(lines)
    errors: list[str] = []
    warnings: list[str] = []

    if not DATE_NAME_RE.match(path.name):
        warnings.append(f"{path.name}: filename does not match YYYY-MM-DD-<slug>.md")

    raw_verdict = extract_field(lines, "Verdict")
    verdict_token = ""
    if not raw_verdict:
        errors.append(f"{path.name}: missing '**Verdict:**' field")
    else:
        m = re.match(r"^([a-zA-Z]+)", raw_verdict)
        token = m.group(1).lower() if m else ""
        if token not in VALID_VERDICTS:
            errors.append(f"{path.name}: invalid Verdict '{raw_verdict}' (expected adopt, adapt, reject, or ask)")
        else:
            verdict_token = token

    raw_conf = extract_field(lines, "Confidence")
    conf_token = ""
    if not raw_conf:
        errors.append(f"{path.name}: missing '**Confidence:**' field")
    else:
        m = re.match(r"^([a-zA-Z]+)", raw_conf)
        token = m.group(1).lower() if m else ""
        if token not in VALID_CONFIDENCE:
            errors.append(f"{path.name}: invalid Confidence '{raw_conf}' (expected high, medium, or low)")
        else:
            conf_token = token

    for req in REQUIRED_SECTIONS:
        if req not in secs:
            errors.append(f"{path.name}: missing '## {req.title()}' section")

    if "criteria check" not in secs:
        warnings.append(f"{path.name}: missing '## Criteria Check' section")

    evidence_lines = secs.get("evidence", [])
    tags = [t.lower() for t in EVIDENCE_TAG_RE.findall("\n".join(evidence_lines))]
    if "evidence" in secs and not tags:
        errors.append(f"{path.name}: '## Evidence' has no labeled items ([measured], [read], or [inferred])")
    elif tags and all(t == "inferred" for t in tags):
        warnings.append(f"{path.name}: '## Evidence' contains only [inferred] items (no [measured] or [read])")

    if not extract_field(lines, "Would reverse if"):
        errors.append(f"{path.name}: missing '**Would reverse if:**' field")

    if verdict_token in ("adopt", "adapt") and conf_token == "low":
        warnings.append(f"{path.name}: Verdict is '{verdict_token}' with low confidence; verify or reconsider 'ask'")

    for m in PLACEHOLDER_RE.finditer("\n".join(lines)):
        errors.append(f"{path.name}: unfilled placeholder '{m.group(0)}'")

    return errors, warnings, (verdict_token or "invalid")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate empirical-research notes under docs/research/")
    parser.add_argument("path", nargs="?", default=".", help="Note .md file, docs/research dir, or project root")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on warnings as well as errors")
    args = parser.parse_args()

    notes = resolve_notes(args.path)
    if notes is None:
        print(f"ERROR: path not found: '{args.path}'", file=sys.stderr)
        return 2
    if not notes:
        print(f"ERROR: no research notes found at '{args.path}'", file=sys.stderr)
        return 2

    all_errors: list[str] = []
    all_warnings: list[str] = []
    verdict_counts: dict[str, int] = {}

    for note in notes:
        errs, warns, verdict = check_note(note)
        all_errors.extend(errs)
        all_warnings.extend(warns)
        verdict_counts[verdict] = verdict_counts.get(verdict, 0) + 1

    for err in all_errors:
        print(f"ERROR: {err}", file=sys.stderr)
    for warn in all_warnings:
        print(f"WARNING: {warn}", file=sys.stderr)

    summary = ", ".join(f"{k}={v}" for k, v in sorted(verdict_counts.items()))
    print(f"Checked {len(notes)} note(s) ({summary}): {len(all_errors)} error(s), {len(all_warnings)} warning(s)")
    if all_errors or (args.strict and all_warnings):
        print("FAIL", file=sys.stderr)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
