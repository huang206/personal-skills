#!/usr/bin/env python3
"""Self-test for empirical-research/scripts/check_research.py (stdlib only)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CHECKER = SKILL_DIR / "scripts" / "check_research.py"

VALID_NOTE = """# File Parse Cache

- **Date:** 2026-12-29
- **Commit:** abc1234
- **Stakes:** low-reversible
- **Budget:** max 4 checks / 20 min (1 reserved for counter-challenge)
- **Verdict:** reject
- **Confidence:** high (measured across 3 sample repos with consistent spread)

## Claim
Adding a parsed-file cache cuts repeat CLI run time by at least 2x (G1) without serving stale results after branch switches.

## Criteria Check
- **Principles:** P2 (violates): hidden cache adds implicit state.
- **Goals:** G1 (untouched): parsing accounts for only 9% of total wall time.
- **Already here:** `src/scanner.py` already batches directory stats.

## Pre-registered Thresholds
- **Adopt if:** repeat run >= 2.0x faster on all 3 repos and output matches byte-for-byte.
- **Adapt if:** >= 1.5x faster with explicit opt-in flag.
- **Reject if:** < 1.3x faster on any repo.
- **Ask if:** speedup passes only at the cost of altering CLI flags.

## Evidence
- [measured] `python3 bench.py --runs 5` -> baseline median 1.82 s (1.76-1.90 s), cached median 1.65 s (1.60-1.72 s), ratio 1.10x (commit abc1234, 2026-12-29)
- [read] `src/scanner.py:42-68` -> subprocess git calls consume ~78% of wall time in profiling trace.

## Counter-Challenge
- **Strongest case to reverse:** Test on the largest monorepo fixture (18k files) to check whether parsing dominates at scale.
- **Result:** Parse share rose to 14%, cache ratio was 1.15x; still below 1.3x reject line.
- **Remaining unknowns:** Cold network filesystems were not benchmarked.

## Verdict and Reversal Condition
- **Summary:** Reject the parse cache. It saves ~10% while introducing stale-cache risk; batching git calls is the real bottleneck to test next.
- **Would reverse if:** A representative repo where AST parsing exceeds 50% of total runtime.
- **Proposed policy updates (unapplied):** none.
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

        # 1. Valid note passes --strict
        n1 = root / "case1" / "docs" / "research" / "2026-12-29-cache-check.md"
        n1.parent.mkdir(parents=True)
        n1.write_text(VALID_NOTE, encoding="utf-8")
        res = run_check([str(n1), "--strict"])
        expect("valid note passes --strict", res.returncode == 0 and "OK" in res.stdout, res.stdout + res.stderr)

        # 2. Project root mode scans docs/research/ and skips README.md
        (n1.parent / "README.md").write_text("# Research Index\n", encoding="utf-8")
        res = run_check([str(root / "case1"), "--strict"])
        expect("dir mode resolves docs/research/ and skips README.md", res.returncode == 0 and "1 note(s)" in res.stdout, res.stdout + res.stderr)

        # 3. Invalid verdict rejected
        n3 = root / "case3" / "2026-12-29-bad-verdict.md"
        n3.parent.mkdir(parents=True)
        n3.write_text(VALID_NOTE.replace("**Verdict:** reject", "**Verdict:** maybe"), encoding="utf-8")
        res = run_check([str(n3)])
        expect("invalid verdict rejected", res.returncode == 1 and "invalid Verdict" in res.stderr, res.stderr)

        # 4. Missing Counter-Challenge rejected
        n4 = root / "case4" / "2026-12-29-no-cc.md"
        n4.parent.mkdir(parents=True)
        no_cc = VALID_NOTE.replace("## Counter-Challenge", "## Notes")
        n4.write_text(no_cc, encoding="utf-8")
        res = run_check([str(n4)])
        expect("missing Counter-Challenge rejected", res.returncode == 1 and "Counter-Challenge" in res.stderr, res.stderr)

        # 5. Unlabeled evidence rejected
        n5 = root / "case5" / "2026-12-29-unlabeled.md"
        n5.parent.mkdir(parents=True)
        unlabeled = VALID_NOTE.replace("[measured] ", "").replace("[read] ", "")
        n5.write_text(unlabeled, encoding="utf-8")
        res = run_check([str(n5)])
        expect("unlabeled evidence rejected", res.returncode == 1 and "no labeled items" in res.stderr, res.stderr)

        # 6. Missing Would reverse if rejected
        n6 = root / "case6" / "2026-12-29-no-rev.md"
        n6.parent.mkdir(parents=True)
        no_rev = VALID_NOTE.replace("- **Would reverse if:** A representative repo where AST parsing exceeds 50% of total runtime.\n", "")
        n6.write_text(no_rev, encoding="utf-8")
        res = run_check([str(n6)])
        expect("missing Would reverse if rejected", res.returncode == 1 and "Would reverse if" in res.stderr, res.stderr)

        # 7. Inference-only evidence warns and fails --strict
        n7 = root / "case7" / "2026-12-29-inferred.md"
        n7.parent.mkdir(parents=True)
        inferred = VALID_NOTE.replace("[measured]", "[inferred]").replace("[read]", "[inferred]")
        n7.write_text(inferred, encoding="utf-8")
        res_norm = run_check([str(n7)])
        res_strict = run_check([str(n7), "--strict"])
        expect(
            "inference-only evidence warns and fails --strict",
            res_norm.returncode == 0 and "only [inferred] items" in res_norm.stderr and res_strict.returncode == 1,
            res_norm.stderr + " | " + res_strict.stderr,
        )

        # 8. adopt with low confidence warns
        n8 = root / "case8" / "2026-12-29-low-conf.md"
        n8.parent.mkdir(parents=True)
        low_adopt = VALID_NOTE.replace("**Verdict:** reject", "**Verdict:** adopt").replace("**Confidence:** high", "**Confidence:** low")
        n8.write_text(low_adopt, encoding="utf-8")
        res = run_check([str(n8)])
        expect(
            "adopt with low confidence warns",
            res.returncode == 0 and "low confidence" in res.stderr,
            res.stderr,
        )

        # 9. Non-dated filename warns
        n9 = root / "case9" / "cache-check.md"
        n9.parent.mkdir(parents=True)
        n9.write_text(VALID_NOTE, encoding="utf-8")
        res = run_check([str(n9)])
        expect(
            "non-dated filename warns",
            res.returncode == 0 and "YYYY-MM-DD-<slug>.md" in res.stderr,
            res.stderr,
        )

    if failures:
        print(f"FAILED: {len(failures)} check(s): {', '.join(failures)}", file=sys.stderr)
        return 1
    print("OK: all empirical-research selftest checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
