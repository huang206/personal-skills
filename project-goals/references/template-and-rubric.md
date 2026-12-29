# Project Goals Template and Rubric

Use this template for `docs/GOALS.md` (or an existing root `GOALS.md`).
Replace every placeholder before finalizing; `scripts/check_goals.py` rejects
unfilled placeholders, missing required fields, and reused `G<n>` IDs.

## Canonical Template

```markdown
# Project Goals

_Agreed with <owner>, <YYYY-MM-DD>._

**Outcome:** <One sentence stating what users can do when this project succeeds, with no feature names.>
**Priority:** <G1 over G2 over G3 when goals conflict.>

## Project Goals

### G1. <Short project-level goal title>
- **Part:** Whole project
- **Metric:** <User-meaningful metric with units and direction, e.g., end-to-end backup time (lower is better)>
- **Command:** `<exact repeatable command>`
- **Baseline:** <measured value and spread> (<YYYY-MM-DD>, commit <sha>)
- **Target:** <threshold + milestone, or open (observed ceiling)>
- **Guardrail:** <what must not degrade + check command>

## Subsystem Goals

### G2. <Short subsystem goal title>
- **Part:** <Failure-isolated subsystem name>
- **Serves:** G1 (<how worsening hurts G1>)
- **Metric:** <Metric with units and direction>
- **Command:** `<exact repeatable command>`
- **Baseline:** <measured value> (<YYYY-MM-DD>, commit <sha>)
- **Target:** <threshold or open>
- **Guardrail:** <what must not degrade + check command>

## Not Goals
- <Tempting activity>: <why this project will not optimize for it>

## History
- <YYYY-MM-DD> <commit-sha>: G1 <value>, G2 <value>, guardrails ok

## Met Goals
<!-- Move achieved goals here as `### G<n>. Title` with date and final value; never reuse IDs. -->
```

For an unattended draft, change the subtitle to `_Draft, not agreed yet._` and
tag unconfirmed targets `(proposed)`.

## Metric Quality Rubric

| Weak metric (avoid) | Strong metric (use) | Why |
| --- | --- | --- |
| Number of tests written | Escaped defect rate or targeted suite pass/fail | Activity counts can rise while quality drops. |
| Lines of code refactored | Build time, p95 latency, or error rate | Measures user/operator outcome, not effort. |
| "Run performance check" | `pytest bench/ --benchmark-only` (median of 5 runs) | Exact command produces reproducible numbers. |
| Latency target alone | Latency target + zero dropped rows / error rate <= 0.1% | Guardrail blocks gaming the primary metric. |
| Folder-level coverage | Failure-isolated subsystem metric tied via `Serves:` | Traces subsystem work directly to project outcome. |

## Sensitivity Test Checklist

Before trusting a new metric or guardrail command:

1. Copy only the minimal test fixture or repo slice to the temp directory
   (`/tmp/opencode/project-goals/`, `/tmp/agy/project-goals/`, or
   `$TMPDIR/project-goals/`).
2. Deliberately introduce the failure the guardrail protects against (or a
   minimal improvement the target rewards).
3. Re-run the exact command from `GOALS.md` against the scratch copy.
4. Confirm the output moves in the expected direction; otherwise tighten or
   replace the command.
5. Delete the scratch copy afterward.

## Handling Noisy Measurements

- Run timing/benchmark commands at least 3 times in a single invocation or loop.
- Record median and min-max spread (for example: `median 420 ms, spread 395-452 ms (n=5)`).
- Treat future changes inside the recorded spread as no difference.
