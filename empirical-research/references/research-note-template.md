# Research Note Template and Falsification Ladder

Save notes under `docs/research/YYYY-MM-DD-<slug>.md`. Replace every
placeholder before running `scripts/check_research.py`.

## Canonical Note Template

```markdown
# <Short Proposal Title>

- **Date:** <YYYY-MM-DD>
- **Commit:** <git-sha-or-na>
- **Stakes:** low-reversible | high-irreversible
- **Budget:** <e.g., max 4 checks / 30 min, 1 reserved for counter-challenge>
- **Verdict:** <adopt | adapt | reject | ask>
- **Confidence:** <high | medium | low> (<one-line reason>)

## Claim
<One falsifiable sentence naming the ask, affected G<n> metric, expected change, and guardrail at risk.>

## Criteria Check
- **Principles:** P<n> (<supports | violates | untouched | unknown>): <brief reason>
- **Goals:** G<n> (<supports | violates | untouched | unknown>): <brief reason and guardrail>
- **Reuse / subtract check:** <whether reusing existing code/skills or removing complexity solves the problem without adding new moving parts>
- **Already here:** <existing code, prior research note, commit, or installed skill covering part of this>

## Pre-registered Thresholds
- **Adopt if:** <observable threshold and guardrail condition>
- **Adapt if:** <specific revision condition>
- **Reject if:** <disconfirming outcome>
- **Ask if:** <unresolved human tradeoff or blocked fact>

## Evidence
- [measured] `<command>` -> <raw output / median + spread> (commit <sha>, <YYYY-MM-DD>)
- [read] <path:line or URL + version> -> <observed fact>
- [inferred] <explicit inference kept separate from direct observations>

## Counter-Challenge
- **Strongest case to reverse:** <edge case, confounder, or smallest fix tested>
- **Result:** <what happened and whether it changed the provisional call>
- **Remaining unknowns:** <untested claims and how they limit confidence>

## Verdict and Reversal Condition
- **Summary:** <lead decision, why it beats keeping baseline, and any proposed alternative>
- **Would reverse if:** <specific observation, dataset change, or human policy edit>
- **Proposed policy updates (unapplied):** <exact wording for PRINCIPLES.md / GOALS.md, or none>
```

## Six-Rung Falsification Ladder

Start at the lowest rung that can distinguish adopt from reject:

| Rung | Check type | Good for | Approval needed |
| --- | --- | --- | --- |
| 1 | `lookup` | Primary docs, lockfiles, git history, prior issues | None (read-only) |
| 2 | `measure` | Run existing benchmarks, queries, or tests on current baseline | None (local read-only) |
| 3 | `spike` | Timeboxed throwaway code in temp dir or disposable worktree | None if local & free |
| 4 | `offline-eval` | Run candidate vs baseline on fixed dataset incl. guardrails | None if local & free |
| 5 | `canary` | Shadow/partial run against real workload | Explicit human approval |
| 6 | `full-build` | Production implementation after cheaper rungs failed to kill it | Explicit human approval |

## Stakes-Based Budget

| Stakes | Example | Minimum effort |
| --- | --- | --- |
| `low-reversible` | Copy tweak, flag flip, small internal helper | Rungs 1-2, short note, 15 min cap |
| `high-irreversible` | Schema migration, public API, dependency adoption, pricing | Rungs 1-4, pre-registered thresholds, human review before building |

When unsure, estimate the cost to undo; that cost sets the budget.

## Evidence Labeling Rules

- `[measured]`: Executed by the agent with reproducible command, input, date,
  and raw output (plus spread if noisy).
- `[read]`: Directly observed in primary docs, source code, git history, or
  issue tracker with path/line or URL and version/date.
- `[inferred]`: Logical deduction not directly measured or read. Never decide
  a verdict on `[inferred]` lines alone.

## Anti-Patterns

- **Research as advocacy:** Gathering only confirming evidence for a decision
  already made.
- **Moving the goalposts:** Adjusting thresholds after seeing numbers without
  disclosing it and running a new test.
- **No baseline:** Claiming "40% faster" without measuring the current state
  under identical conditions.
- **Verdict in chat only:** Unrecorded decisions get re-litigated next quarter.
- **Spike leaked into main:** Throwaway prototypes must stay in temp dirs and
  be rebuilt cleanly only if adopted.
