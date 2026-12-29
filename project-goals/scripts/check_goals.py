#!/usr/bin/env python3
"""Validate a project's GOALS.md (Python 3 standard library only).

Usage:
    python3 check_goals.py [path] [--strict] [--max-age-days 90] [--today YYYY-MM-DD]

When `path` is a directory (default: `.`), checks `docs/GOALS.md` first,
then `GOALS.md`. Pass an explicit `.md` file path to validate it directly.

Exit codes:
    0  OK (or warnings only without --strict)
    1  Errors found (or warnings found with --strict)
    2  Target file not found or invalid arguments
"""

from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

GOAL_HEAD_RE = re.compile(r"^###\s+(G\d+)\.\s*(.+)$")
H2_RE = re.compile(r"^##\s+(.+)$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
FIELD_RE_TEMPLATE = r"^(?:-\s+)?\*\*{field}:\*\*\s*(.*)$"
OUTCOME_RE = re.compile(r"^\*\*Outcome:\*\*\s*(.+)$", re.MULTILINE)
ISO_DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")

REQUIRED_FIELDS = ("Metric", "Command", "Baseline", "Target", "Guardrail")
PLACEHOLDER_RE = re.compile(
    r"(?:\bTODO\b|\bTBD\b|\bFIXME\b|<exact\b|<measured\b|<target\b|<YYYY-MM-DD>|<owner>|<commit-sha>|\[待补充)",
    re.IGNORECASE,
)


def resolve_target(raw_path: str) -> Path | None:
    p = Path(raw_path)
    if p.is_file():
        return p
    if p.is_dir():
        for rel in (Path("docs") / "GOALS.md", Path("GOALS.md")):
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


def parse_goals(lines: list[str]) -> tuple[list[dict], list[dict], set[str]]:
    active: list[dict] = []
    met: list[dict] = []
    h2_titles: set[str] = set()
    section_kind = "other"
    current: dict | None = None

    def flush() -> None:
        nonlocal current
        if current is None:
            return
        if current["section"] == "met":
            met.append(current)
        else:
            active.append(current)
        current = None

    for line in lines:
        m_h2 = H2_RE.match(line)
        if m_h2:
            flush()
            title = m_h2.group(1).strip().lower()
            h2_titles.add(title)
            if title.startswith("subsystem"):
                section_kind = "subsystem"
            elif title.startswith("project goals") or title.startswith("goals"):
                section_kind = "project"
            elif title.startswith("met goals") or title.startswith("retired goals"):
                section_kind = "met"
            else:
                section_kind = "other"
            continue

        m_goal = GOAL_HEAD_RE.match(line)
        if m_goal and section_kind in ("project", "subsystem", "met"):
            flush()
            current = {
                "id": m_goal.group(1),
                "title": m_goal.group(2).strip(),
                "section": section_kind,
                "body": [],
            }
            continue

        if current is not None:
            current["body"].append(line)

    flush()
    return active, met, h2_titles


def check_file(
    path: Path,
    today: datetime.date,
    max_age_days: int,
) -> tuple[list[str], list[str], int, int]:
    text = path.read_text(encoding="utf-8")
    raw_lines = text.splitlines()
    lines = strip_fences(text)
    non_fence_text = "\n".join(lines)
    active, met, h2_titles = parse_goals(lines)

    errors: list[str] = []
    warnings: list[str] = []

    if not OUTCOME_RE.search(non_fence_text):
        errors.append(f"{path.name}: missing '**Outcome:**' line")

    if not active:
        errors.append(f"{path.name}: no active goals found (expected '### G1. Title' under '## Project Goals' or '## Subsystem Goals')")

    seen_ids: dict[str, str] = {}
    for entry in active + met:
        gid = entry["id"]
        if gid in seen_ids:
            errors.append(f"{path.name}: duplicate or reused goal ID '{gid}' in {seen_ids[gid]} and {entry['section']}")
        else:
            seen_ids[gid] = entry["section"]

    for entry in active:
        gid = entry["id"]
        label = f"{gid} ({entry['section']})"
        req = list(REQUIRED_FIELDS)
        if entry["section"] == "subsystem":
            req.append("Serves")
        for field in req:
            val = extract_field(entry["body"], field)
            if not val:
                errors.append(f"{path.name} [{label}]: missing '**{field}:**'")

        baseline = extract_field(entry["body"], "Baseline")
        if baseline:
            if "not measured" in baseline.lower():
                warnings.append(f"{path.name} [{label}]: baseline is 'not measured'; instrument and record a value")
            else:
                dm = ISO_DATE_RE.search(baseline)
                if not dm:
                    warnings.append(f"{path.name} [{label}]: baseline has no ISO date (YYYY-MM-DD)")
                else:
                    try:
                        measured_date = datetime.date.fromisoformat(dm.group(1))
                        age = (today - measured_date).days
                        if age > max_age_days:
                            warnings.append(
                                f"{path.name} [{label}]: baseline date {measured_date.isoformat()} is {age} days old (> {max_age_days}); re-measure"
                            )
                    except ValueError:
                        warnings.append(f"{path.name} [{label}]: invalid baseline date '{dm.group(1)}'")

    for m in PLACEHOLDER_RE.finditer(non_fence_text):
        errors.append(f"{path.name}: unfilled placeholder '{m.group(0)}'")

    if not any(t.startswith("not goals") for t in h2_titles):
        warnings.append(f"{path.name}: missing '## Not Goals' section")
    if not any(t.startswith("history") for t in h2_titles):
        warnings.append(f"{path.name}: missing '## History' section")
    if len(raw_lines) > 120:
        warnings.append(f"{path.name}: {len(raw_lines)} lines; keep concise (<= 120 lines)")

    return errors, warnings, len(active), len(met)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate docs/GOALS.md or GOALS.md")
    parser.add_argument("path", nargs="?", default=".", help="Project root directory or explicit GOALS.md path")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on warnings as well as errors")
    parser.add_argument("--max-age-days", type=int, default=90, help="Warn if baseline date is older than N days (default: 90)")
    parser.add_argument("--today", default=None, help="Override current date as YYYY-MM-DD (useful for tests)")
    args = parser.parse_args()

    target = resolve_target(args.path)
    if target is None:
        print(f"ERROR: GOALS.md not found at '{args.path}' (checked docs/GOALS.md and GOALS.md)", file=sys.stderr)
        return 2

    if args.today:
        try:
            today = datetime.date.fromisoformat(args.today)
        except ValueError:
            print(f"ERROR: invalid --today date '{args.today}' (expected YYYY-MM-DD)", file=sys.stderr)
            return 2
    else:
        today = datetime.date.today()

    errors, warnings, n_active, n_met = check_file(target, today, args.max_age_days)
    for err in errors:
        print(f"ERROR: {err}", file=sys.stderr)
    for warn in warnings:
        print(f"WARNING: {warn}", file=sys.stderr)

    print(f"Checked {target}: {n_active} active goal(s), {n_met} met goal(s), {len(errors)} error(s), {len(warnings)} warning(s)")
    if errors or (args.strict and warnings):
        print("FAIL", file=sys.stderr)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
