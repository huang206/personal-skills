---
name: empirical-research
description: >-
  Evaluate a new ask, feature idea, architecture option, or tool adoption
  empirically against the project's design principles and goals using the
  cheapest check that could disprove it, pre-registered thresholds, a mandatory
  counter-challenge, and a recorded verdict note (docs/research/YYYY-MM-DD-<slug>.md).
  Use for "should we build X", "is Y worth it", or comparing options with
  evidence (实证调研, 需求评估, 方案验证, 可行性验证, 该不该做). Skip single-lookup
  docs questions; use tech-writing for polishing formal stakeholder reports.
license: MIT
---

# Empirical Research

Plausible ideas get built and odd ideas get dismissed without tests. This skill
runs the same disciplined loop on both: check fit against decided principles
and goals, run the cheapest authorized check that could *disprove* the claim,
challenge the provisional result, and write down one verdict with evidence.

## Platform Terminology

- **Parent:** The main agent that checks criteria, runs experiments/spikes,
  writes the research note, and runs `check_research.py`.

### Harness Mapping (`opencode` / `agy`)

- **`opencode`:** `read` for file inspection; `shell` for baselines, spikes,
  `git`, and `check_research.py`.
- **`agy` (Antigravity):** `read_file` for file inspection; `run_command` for
  all baselines, spikes, `git`, and `check_research.py`. Read-only subagent
  sandboxes cannot execute shell without user namespaces, so the parent runs
  every command and experiment directly.
- **Temp directory:** `/tmp/opencode/empirical-research/` in `opencode`,
  `/tmp/agy/empirical-research/` in `agy`, otherwise
  `$TMPDIR/empirical-research/`. Put every throwaway spike and raw output
  there (or in a disposable git worktree removed afterward); never leave
  unapproved edits in the target repository.
- Pass absolute paths whenever a path crosses a tool boundary.

## Six-Step Workflow

Read [references/research-note-template.md](references/research-note-template.md)
for the note schema, 6-rung falsification ladder, and stakes-based budget.

### 1. Frame as a Falsifiable Claim

Convert solution asks ("add Redis") into the underlying problem and one claim
that can turn out false:

- What user or system outcome should change?
- Which `G<n>` metric should move, by how much, and which guardrail is at risk?
- What observable result rules the proposal out?

Verify the problem actually exists in this project before testing a solution.

### 2. Desk Check Against Decisions, Goals, and Prior Work

Load the project's canonical principles (`docs/PRINCIPLES.md` or
`PRINCIPLES.md`) and goals (`docs/GOALS.md` or `GOALS.md`). Search repo code,
`git log` (reverts and declined PRs), existing `docs/research/` notes, and
installed skills for prior attempts or existing coverage.

Record each relevant principle and goal as `supports`, `violates`, `untouched`,
or `unknown`, with file/line citations.

- **Occam's Razor (reuse-or-subtract check):** Before testing any additive
  proposal (new cache, dependency, feature, or abstraction), explicitly check
  whether reusing an existing module/skill or deleting/simplifying existing
  complexity already solves the problem.
- Missing principles or goals do *not* block research: infer 2-3 provisional
  criteria, label them `[inferred]`, and recommend `design-principles` or
  `project-goals` at the end.
- A clear violation of an agreed principle or a still-valid prior rejection
  can settle the question immediately; jump to Step 6 with the citing evidence.

### 3. Pre-register Thresholds and Budget

Create `docs/research/YYYY-MM-DD-<slug>.md` *before* running tests. Write down:

- **Pre-registered thresholds:** explicit `Adopt if`, `Adapt if`, `Reject if`,
  and `Ask if` rules.
- **Stakes:** `low-reversible` or `high-irreversible` (undo cost sets budget).
- **Budget:** small cap on checks, time, or cost. Reserve one check for
  Step 5.

Do not silently move thresholds after seeing numbers. Changing thresholds
after results requires a fresh test and explicit disclosure in the note.

### 4. Run the Cheapest Falsifying Check

Pick the lowest rung from the 6-rung ladder in
[references/research-note-template.md](references/research-note-template.md)
that can actually settle the riskiest assumption:

`1-lookup` -> `2-measure` -> `3-spike` -> `4-offline-eval` -> `5-canary` -> `6-full-build`

Rules while gathering evidence:

- Measure baseline before the candidate change on identical inputs and machine.
- Repeat noisy measurements at least 3 times and report median + spread. A gap
  inside the spread is no difference.
- Inspect actual outputs line by line, not only summary scores.
- Keep throwaway code strictly in the temp directory or a disposable worktree.
- Require explicit human approval before paid API calls, production access,
  real user data, or external public actions.
- Label every evidence line `[measured]` (command + raw numbers + commit),
  `[read]` (source path or URL + version/date), or `[inferred]`. An
  `[inferred]` claim alone never decides a verdict.
- Stop at the budget limit and report what remains unknown.

### 5. Challenge the Provisional Verdict

Spend the reserved check on the strongest case *for reversing* your tentative
answer: replay an adversarial edge case, remove a likely confounder, or test the
smallest viable fix for a rejected proposal.

- Record conflicting or surprising results honestly.
- If a proposed fix introduces a new failure mode, test that too or list it as
  an untested follow-up.
- Never report a planned or blocked check as evidence.

### 6. Deliver Verdict and Finish the Note

Open the reply with exactly one verdict, followed by confidence, decisive
evidence, and reversal condition:

- **adopt:** meets stated thresholds and respects constraints.
- **adapt:** a specific tested variant meets the bar; state exact changes.
- **reject:** evidence or agreed principles rule it out as stated.
- **ask:** remaining uncertainty is a genuine human judgment (taste, risk
  appetite, policy) or blocked authority that no permitted check within budget
  can settle. Never use `ask` to dodge a measurable fact.

Finish `docs/research/YYYY-MM-DD-<slug>.md`, delete scratch copies/worktrees,
and leave the note uncommitted unless asked to commit.

## Permission Boundary (Non-Negotiable)

- A verdict grants **no** permission to implement, deploy, or alter policy.
- Never unilaterally edit `PRINCIPLES.md` or `GOALS.md`. When evidence exposes
  a gap or contradicts an agreed rule/goal, record the exact proposed wording
  in the research note and wait for human sign-off.

## Hard Check

Run the stdlib-only checker after finishing the note:

```sh
python3 <skill-dir>/scripts/check_research.py <note-path-or-project-root>
```

Pass `--strict` to fail on warnings too. Fix every `ERROR` and address or
explain each `WARNING`.

## Related Skills

- `design-principles` / `project-goals`: supply the governing decision rules
  and measurable targets.
- `postgres-review` / `security-audit`: use for specialized database or
  security evidence collection.
- `tech-writing`: use after a verdict when stakeholders need a formal,
  polished RFC, ADR, or long-form research report.
