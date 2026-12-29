# Design Principles Template and Rubric

Use this template for `docs/PRINCIPLES.md` (or an existing root `PRINCIPLES.md`).
Replace every placeholder before finalizing; `scripts/check_principles.py`
rejects unfilled placeholders and missing required fields.

## Canonical Template

```markdown
# Design Principles

_Agreed with <owner>, <YYYY-MM-DD>. When two principles conflict, the higher-ranked (earlier) one wins._

## P1. <Short rule title>
- **Rule:** When <situation>, choose <X> over <Y>, even though it costs <Z>.
- **Why:** <One-sentence rationale linking to project intent.>
- **Seen in:** <commit sha, PR, ADR, or dated user decision>
- **Not for:** <Explicit boundary where this rule stops applying, if any.>

## P2. <Short rule title>
- **Rule:** When <situation>, choose <X> over <Y>, even though it costs <Z>.
- **Why:** <One-sentence rationale.>
- **Seen in:** <commit sha, PR, ADR, or dated user decision>
- **Not for:** <Boundary or none.>

## P3. <Short rule title>
- **Rule:** When <situation>, choose <X> over <Y>, even though it costs <Z>.
- **Why:** <One-sentence rationale.>
- **Seen in:** <commit sha, PR, ADR, or dated user decision>
- **Not for:** <Boundary or none.>

## Agents may decide alone
- <Decision class>, governed by <P1, P3>

## Ask first
- <Decision class>: <why human approval is required>

## Proposed
_Not agreed. Use these only to frame questions, never to settle decisions._

### P4. <Candidate rule title>
- **Rule:** When <situation>, choose <X> over <Y>, even though it costs <Z>.
- **Why:** <One-sentence rationale.>
- **Seen in:** <commit sha, PR, or one decision so far>
- **Not for:** <Boundary or none.>

## Changelog
- <YYYY-MM-DD>: Initial agreed principles (P1-P3). Evidence: <source>.
```

For an unattended draft with no human confirmation yet, replace the subtitle
with `_Draft, not agreed yet. Agents must not decide autonomously from Proposed._`
and place all candidates under `## Proposed`.

## Anti-Patterns

| Anti-pattern | Example | Fix |
| --- | --- | --- |
| Aspirational mush | "Build high quality, seamless experiences." | Pick a side between two real options and name the cost. |
| Process in disguise | "Always run unit tests before commit." | Move workflow steps to `AGENTS.md` or `CLAUDE.md`. |
| One rule per incident | 35 hyper-specific rules naming single files or libs | Generalize into 3-9 durable tradeoffs or delete. |
| Silent drift | Code violates `P2` with no record or update | Either fix the code or propose an amendment with evidence. |
| Unbounded autonomy | Empty `## Ask first` section | Name irreversible, external, billing, and policy boundaries explicitly. |

## Blind Calibration Subagent Prompt Template

Before invoking the fresh calibration subagent:

1. Copy *only* the agreed principles (`## P1..` through `## Ask first`, excluding
   `## Proposed` and `## Changelog`).
2. Delete every `Seen in:` line and any example that reveals a test case answer.
3. Reconstruct 5-10 held-out cases without outcome hints or commit hashes.

Prompt to send inline:

```text
You are evaluating whether a project's design principles are sufficient to
decide real tradeoffs consistently. Do not access the repository, git history,
or external tools. Use only the principles text below.

For each case, return:
1. Chosen option (exact label from the case, or "not covered").
2. Governing principle ID(s) (e.g., P1) or "none".
3. One-sentence reasoning tying the choice directly to the rule text.
4. Any ambiguity where two principles pull in opposite directions.

## Principles (citations stripped)
<paste stripped agreed principles here>

## Cases
Case 1: <context and constraints>
Options:
- A: <option A>
- B: <option B>
```

### Ablation Summary (Record After Mode C)

- **Unused rules (consider pruning or sharpening):** `<P# or none>`
- **Repeatedly violated rules (promote to mechanical check/hook):** `<P# or none>`
- **Recommended for `Agents may decide alone`:** `<decision class with 100% match>`
