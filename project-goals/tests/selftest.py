#!/usr/bin/env python3
"""Self-test for project-goals/scripts/check_goals.py (stdlib only)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CHECKER = SKILL_DIR / "scripts" / "check_goals.py"

VALID_DOC = """# Project Goals

_Agreed with alice, 2026-12-29._

**Outcome:** Developers can run reliable offline backups and restore any snapshot in under 10 seconds.
**Priority:** G1 over G2 when goals conflict.

## Project Goals

### G1. Fast, lossless restores
- **Part:** Whole project
- **Metric:** End-to-end restore wall time for 1 GB fixture (seconds, lower is better)
- **Command:** `python3 scripts/bench_restore.py --runs 5`
- **Baseline:** median 14.2 s, spread 13.8-15.1 s (2026-12-20, commit abc1234)
- **Target:** <= 10.0 s by v1.0
- **Guardrail:** SHA-256 checksum matches source on 100% of restored files (`python3 scripts/verify_checksums.py`)

## Subsystem Goals

### G2. Index lookup latency
- **Part:** Snapshot index
- **Serves:** G1 (slow lookups dominate restore start time)
- **Metric:** p95 lookup latency over 50k entries (ms, lower is better)
- **Command:** `python3 scripts/bench_index.py --runs 5`
- **Baseline:** median 180 ms, spread 170-192 ms (2026-12-20, commit abc1234)
- **Target:** <= 60 ms
- **Guardrail:** Peak RSS <= 256 MB during lookup

## Not Goals
- Cloud sync replication: outside v1 offline scope.

## History
- 2026-12-20 abc1234: G1 14.2 s, G2 180 ms, guardrails ok

## Met Goals

### G3. Deterministic archive format
- **Completed:** 2026-11-10 (commit 1122334), byte-identical across repeated runs.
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

        # 1. Valid docs/GOALS.md passes --strict
        g1 = root / "case1" / "docs" / "GOALS.md"
        g1.parent.mkdir(parents=True)
        g1.write_text(VALID_DOC, encoding="utf-8")
        res = run_check([str(root / "case1"), "--strict", "--today", "2026-12-29"])
        expect("valid docs/GOALS.md passes --strict", res.returncode == 0 and "OK" in res.stdout, res.stdout + res.stderr)

        # 2. Root GOALS.md fallback discovery works
        g2 = root / "case2" / "GOALS.md"
        g2.parent.mkdir(parents=True)
        g2.write_text(VALID_DOC, encoding="utf-8")
        res = run_check([str(root / "case2"), "--strict", "--today", "2026-12-29"])
        expect("root GOALS.md discovery works", res.returncode == 0 and "OK" in res.stdout, res.stdout + res.stderr)

        # 3. Missing Guardrail field rejected
        g3 = root / "case3" / "docs" / "GOALS.md"
        g3.parent.mkdir(parents=True)
        no_guard = VALID_DOC.replace("- **Guardrail:** Peak RSS <= 256 MB during lookup\n", "")
        g3.write_text(no_guard, encoding="utf-8")
        res = run_check([str(g3), "--today", "2026-12-29"])
        expect("missing Guardrail rejected", res.returncode == 1 and "missing '**Guardrail:**'" in res.stderr, res.stderr)

        # 4. Subsystem goal missing Serves rejected
        g4 = root / "case4" / "docs" / "GOALS.md"
        g4.parent.mkdir(parents=True)
        no_serves = VALID_DOC.replace("- **Serves:** G1 (slow lookups dominate restore start time)\n", "")
        g4.write_text(no_serves, encoding="utf-8")
        res = run_check([str(g4), "--today", "2026-12-29"])
        expect("subsystem goal missing Serves rejected", res.returncode == 1 and "missing '**Serves:**'" in res.stderr, res.stderr)

        # 5. Reused G1 ID in Met Goals rejected
        g5 = root / "case5" / "docs" / "GOALS.md"
        g5.parent.mkdir(parents=True)
        reused = VALID_DOC.replace("### G3.", "### G1.")
        g5.write_text(reused, encoding="utf-8")
        res = run_check([str(g5), "--today", "2026-12-29"])
        expect("reused G1 ID in Met Goals rejected", res.returncode == 1 and "duplicate or reused goal ID 'G1'" in res.stderr, res.stderr)

        # 6. Unfilled TODO placeholder rejected
        g6 = root / "case6" / "docs" / "GOALS.md"
        g6.parent.mkdir(parents=True)
        todo = VALID_DOC.replace("<= 60 ms", "TODO ms")
        g6.write_text(todo, encoding="utf-8")
        res = run_check([str(g6), "--today", "2026-12-29"])
        expect("TODO placeholder rejected", res.returncode == 1 and "unfilled placeholder 'TODO'" in res.stderr, res.stderr)

        # 7. Stale baseline (>90 days) warns and fails --strict
        g7 = root / "case7" / "docs" / "GOALS.md"
        g7.parent.mkdir(parents=True)
        stale = VALID_DOC.replace("(2026-12-20, commit abc1234)", "(2026-08-01, commit abc1234)", 1)
        g7.write_text(stale, encoding="utf-8")
        res_norm = run_check([str(g7), "--today", "2026-12-29"])
        res_strict = run_check([str(g7), "--strict", "--today", "2026-12-29"])
        expect(
            "stale baseline warns and fails --strict",
            res_norm.returncode == 0 and "re-measure" in res_norm.stderr and res_strict.returncode == 1,
            res_norm.stderr + " | " + res_strict.stderr,
        )

        # 8. not measured baseline warns (not hard error)
        g8 = root / "case8" / "docs" / "GOALS.md"
        g8.parent.mkdir(parents=True)
        unmeasured = VALID_DOC.replace(
            "median 180 ms, spread 170-192 ms (2026-12-20, commit abc1234)",
            "not measured (next: add fixture benchmark script)",
        )
        g8.write_text(unmeasured, encoding="utf-8")
        res = run_check([str(g8), "--today", "2026-12-29"])
        expect(
            "not measured baseline warns without hard error",
            res.returncode == 0 and "baseline is 'not measured'" in res.stderr,
            res.stderr,
        )

    if failures:
        print(f"FAILED: {len(failures)} check(s): {', '.join(failures)}", file=sys.stderr)
        return 1
    print("OK: all project-goals selftest checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
