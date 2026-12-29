#!/usr/bin/env python3
"""Self-test for design-principles/scripts/check_principles.py (stdlib only)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CHECKER = SKILL_DIR / "scripts" / "check_principles.py"

VALID_DOC = """# Design Principles

_Agreed with alice, 2026-12-29. When two principles conflict, the higher-ranked (earlier) one wins._

## P1. Preserve user data over write speed
- **Rule:** When durability conflicts with ingestion throughput, choose fsynced writes over buffered fire-and-forget, even though it costs 20% peak QPS.
- **Why:** Users cannot recover lost records after a crash.
- **Seen in:** commit abc1234, PR 12.
- **Not for:** Ephemeral metrics caches.

## P2. Explicit boundaries over implicit magic
- **Rule:** When implicit discovery conflicts with explicit configuration, choose explicit config over silent fallback, even though it adds one setup line.
- **Why:** Silent fallbacks hide misconfigurations until production.
- **Seen in:** commit def5678, ADR 003.
- **Not for:** Interactive CLI prompts.

## P3. Reuse existing helpers over new dependencies
- **Rule:** When a small stdlib helper works, choose local code over adding a third-party package, even though it means maintaining 40 lines ourselves.
- **Why:** Fewer dependencies keep upgrades and security reviews bounded.
- **Seen in:** commit 7890abc.
- **Not for:** Cryptography or parsing complex formats.

## Agents may decide alone
- Choosing stdlib helpers under 100 lines, governed by P3.

## Ask first
- Adding any external dependency or changing on-disk data format: irreversible maintenance cost.

## Proposed
_Not agreed. Use these only to frame questions, never to settle decisions._

### P4. Prefer flat modules over deep nesting
- **Rule:** When adding a new utility, choose a flat module over creating a nested subpackage, even though top-level directories hold more files.
- **Why:** Shallow layouts speed up navigation.
- **Seen in:** one decision so far (commit 1122334).
- **Not for:** Generated bindings.

## Changelog
- 2026-12-29: Initial agreed principles (P1-P3). Evidence: git log review.
"""

DRAFT_ONLY_DOC = """# Design Principles

_Draft, not agreed yet. Agents must not decide autonomously from Proposed._

## Proposed

### P1. Explicit over implicit
- **Rule:** When convenience conflicts with predictability, choose explicit config over auto-detection, even though it adds boilerplate.
- **Why:** Reduces surprising runtime behavior.
- **Seen in:** one decision so far (commit 1111111).

### P2. Keep scripts dependency-free
- **Rule:** When writing repo tooling, choose Python stdlib over external packages, even though parsing takes slightly more code.
- **Why:** Keeps installation zero-setup.
- **Seen in:** one decision so far (commit 2222222).
"""


def run_check(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CHECKER)] + args,
        capture_output=True,
        text=True,
        check=False,
    )


def main() -> int:
    failures: list[str] = []

    def expect(label: str, cond: bool, detail: str = "") -> None:
        print(f"  {'ok' if cond else 'FAIL'}: {label}" + (f" ({detail})" if not cond and detail else ""))
        if not cond:
            failures.append(label)

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        # 1. Valid docs/PRINCIPLES.md passes --strict
        p1 = root / "case1" / "docs" / "PRINCIPLES.md"
        p1.parent.mkdir(parents=True)
        p1.write_text(VALID_DOC, encoding="utf-8")
        res = run_check([str(root / "case1"), "--strict"])
        expect("valid docs/PRINCIPLES.md passes --strict", res.returncode == 0 and "OK" in res.stdout, res.stdout + res.stderr)

        # 2. Root PRINCIPLES.md fallback discovery works
        p2 = root / "case2" / "PRINCIPLES.md"
        p2.parent.mkdir(parents=True)
        p2.write_text(VALID_DOC, encoding="utf-8")
        res = run_check([str(root / "case2"), "--strict"])
        expect("root PRINCIPLES.md discovery works", res.returncode == 0 and "OK" in res.stdout, res.stdout + res.stderr)

        # 3. Draft-only passes normally with warning, fails --strict
        p3 = root / "case3" / "docs" / "PRINCIPLES.md"
        p3.parent.mkdir(parents=True)
        p3.write_text(DRAFT_ONLY_DOC, encoding="utf-8")
        res_norm = run_check([str(root / "case3")])
        res_strict = run_check([str(root / "case3"), "--strict"])
        expect(
            "draft-only warns and fails --strict",
            res_norm.returncode == 0 and "WARNING" in res_norm.stderr and res_strict.returncode == 1,
            res_norm.stderr + " | " + res_strict.stderr,
        )

        # 4. Duplicate P1 ID across agreed and proposed
        p4 = root / "case4" / "docs" / "PRINCIPLES.md"
        p4.parent.mkdir(parents=True)
        p4.write_text(VALID_DOC.replace("### P4.", "### P1."), encoding="utf-8")
        res = run_check([str(p4)])
        expect("duplicate P1 ID rejected", res.returncode == 1 and "duplicate principle ID" in res.stderr, res.stderr)

        # 5. Missing Rule / Seen in field
        p5 = root / "case5" / "docs" / "PRINCIPLES.md"
        p5.parent.mkdir(parents=True)
        broken = VALID_DOC.replace("- **Seen in:** commit 7890abc.\n", "")
        p5.write_text(broken, encoding="utf-8")
        res = run_check([str(p5)])
        expect("missing Seen in field rejected", res.returncode == 1 and "missing '**Seen in:**'" in res.stderr, res.stderr)

        # 6. Unfilled TODO and <YYYY-MM-DD> placeholder
        p6 = root / "case6" / "docs" / "PRINCIPLES.md"
        p6.parent.mkdir(parents=True)
        p6.write_text(VALID_DOC.replace("2026-12-29", "<YYYY-MM-DD>").replace("Shallow layouts", "TODO layouts"), encoding="utf-8")
        res = run_check([str(p6)])
        expect(
            "placeholders rejected",
            res.returncode == 1 and "unfilled placeholder" in res.stderr and "<YYYY-MM-DD>" in res.stderr and "TODO" in res.stderr,
            res.stderr,
        )

        # 7. Vague phrase + missing tradeoff phrasing warns
        p7 = root / "case7" / "docs" / "PRINCIPLES.md"
        p7.parent.mkdir(parents=True)
        vague = VALID_DOC.replace(
            "- **Rule:** When a small stdlib helper works, choose local code over adding a third-party package, even though it means maintaining 40 lines ourselves.",
            "- **Rule:** Always write clean code and follow best practices.",
        )
        p7.write_text(vague, encoding="utf-8")
        res = run_check([str(p7)])
        expect(
            "vague phrase and missing tradeoff trigger warnings",
            res.returncode == 0 and "lacks tradeoff wording" in res.stderr and "write clean code" in res.stderr,
            res.stderr,
        )

        # 8. Missing file exits 2
        res = run_check([str(root / "nonexistent")])
        expect("missing file exits 2", res.returncode == 2, f"rc={res.returncode} {res.stderr}")

    if failures:
        print(f"FAILED: {len(failures)} check(s): {', '.join(failures)}", file=sys.stderr)
        return 1
    print("OK: all design-principles selftest checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
