---
name: design-principles
description: >-
  Establish, apply, blind-calibrate, and amend a project's durable decision
  principles (docs/PRINCIPLES.md, reusing root PRINCIPLES.md if present). Use
  for writing design principles, resolving recurring tradeoffs, calibrating
  whether agents can decide autonomously, or recording a overruled choice
  (设计原则, 决策原则, 权衡规则, 原则校准). Not for visual/UI styling, long-form
  architecture specs (use design-doc-mermaid or tech-writing), process
  checklists (AGENTS.md), or success metrics (use project-goals).
license: MIT
---

# Design Principles

Code shows what a project does, not which choices were deliberate tradeoffs.
This skill maintains a short canonical file of durable decision rules so
agents can resolve recurring tradeoffs the same way the maintainer would,
without guessing or repeatedly asking.

## What Counts as a Durable Principle

Keep an item only when all three hold:

1. **It picks a side:** Two defensible options exist and the rule chooses one.
2. **It names a cost:** It states what the project accepts giving up. Statements
   nobody would disagree with ("write clean code") settle nothing.
3. **It survives rewrites:** It guides future unfamiliar choices. Versions,
   paths, and workflow steps belong in `AGENTS.md` or `CLAUDE.md`; one-off
   irreversible choices belong in an ADR.

## Canonical Artifact Location

- Reuse an existing `docs/PRINCIPLES.md` or root `PRINCIPLES.md` in place.
- When creating a new file, default to `docs/PRINCIPLES.md`.
- Maintain one source of truth under ~100 lines. Other docs link to it
  instead of copying rules.

## Platform Terminology

- **Parent:** The main agent that inspects history, interviews the human, edits
  files (with approval), and runs the checker script.
- **Calibration subagent:** A fresh, isolated context with no repo, git
  history, or conversation access used strictly for pure-reasoning blind checks.

### Harness Mapping (`opencode` / `agy`)

- **`opencode`:** `read` for file inspection; `shell` for `git` and
  `check_principles.py`; `task` to run the isolated blind calibration subagent.
- **`agy` (Antigravity):** `read_file` for file inspection; `run_command` for
  `git` and `check_principles.py`; `invoke_subagent` with `TypeName: "research"`
  for blind calibration (pass the stripped rules inline and explicitly instruct
  it not to read repository files). Parent runs all shell commands because
  read-only subagent sandboxes cannot execute shell without user namespaces.
- **Temp directory:** `/tmp/opencode/design-principles/` in `opencode`,
  `/tmp/agy/design-principles/` in `agy`, otherwise
  `$TMPDIR/design-principles/`. Never leave scratch files in the target repo.
- Pass absolute paths whenever a path crosses a tool boundary.

## Operating Modes

Read [references/template-and-rubric.md](references/template-and-rubric.md)
before drafting a new file or running blind calibration.

### Mode A: Bootstrap or Draft

1. **Mine past decisions first:** Inspect `git log` with full commit messages
   (prioritize reverts and rejected work), closed PR discussions, ADRs,
   `README.md`, `AGENTS.md` / `CLAUDE.md`, and why-comments. Note each as
   `chose X over Y, because Z, source`. Verify the code still matches.
   If more than ~12 decisions exist, hold out 5-10 for Mode C before drafting.
2. **Interview when history is thin:** If fewer than 5 real decisions exist,
   ask 3-5 focused tradeoff questions (two defensible options each, one at a
   time with a recommended guess).
3. **Draft 3-9 priority-ordered principles (`P1..P9`):** Group decisions that
   pull in the same direction. Mark single-instance rules as tentative. Order
   by precedence so the earlier principle wins conflicts.
4. **Confirm one at a time:** Show each candidate with its supporting sources
   so the human can approve, reword, or drop it. Confirm rank order last.
   If no human is available to confirm, put every candidate under
   `## Proposed`, add the header `Draft, not agreed yet`, skip Mode C, and
   state clearly that agents cannot decide autonomously from `## Proposed`.
5. **Write the file and run the checker** (see Hard Check below).

### Mode B: Apply to a Decision

1. Load the canonical principles file *before* proposing options.
2. Cite only the 1-3 `P<n>` principles that actually govern the tradeoff.
3. For each cited rule, state the concrete option it selects and the cost it
   accepts.
4. If two principles conflict, follow the higher-ranked (earlier) one and flag
   the tension for the human.
5. If no agreed principle covers the case, decide cautiously or ask, and report
   the gap as a candidate principle without adding it to the agreed section.

### Mode C: Blind Calibration (Eval)

Do not grade yourself after seeing the historical answers.

1. Select 5-10 held-out past decisions not used to draft the wording (or
   upcoming concrete dilemmas answered by the human in advance).
2. Write a temporary copy in the temp directory containing *only* the agreed
   principles (omit `## Proposed`), with all `Seen in:` lines and any
   answer-leaking examples stripped out. If stripping removes essential rule
   meaning, pick a different test case.
3. Reconstruct each case as situation, constraints, and plausible options
   without hinting at the outcome.
4. Launch a fresh calibration subagent with only the stripped principles text
   and the reconstructed cases. Instruct it to pick an option and cite the
   governing `P<n>`, or reply `not covered`.
   If no isolated subagent is available, output the prepared cases and mark
   the principles page `untested`.
5. Compare results with actual decisions and report:
   `X of Y matched, D differed, G not covered`.
   - **Matched:** rule holds.
   - **Differed:** present both to the human; either the rule or the old
     decision needs revision.
   - **Not covered:** ask whether to add a rule or list that class under
     `## Ask first`.
6. Recommend adding a decision class to `## Agents may decide alone` only when
   all calibration cases for that class matched. Run a brief **rule ablation
   check**:
   - Rules never cited across the held-out set whose removal does not reduce
     match rate: flag as redundant and propose deleting or sharpening them.
   - Rules that apply repeatedly yet agents still miss: prose alone is failing;
     propose promoting them to a mechanical check (linter, test, or hook)
     instead of adding more prose.
   Delete the temp copy afterward.

### Mode D: Amend

- Only the human moves a rule out of `## Proposed`, changes agreed wording, or
  adds an item to `## Agents may decide alone`.
- **Compounding threshold:** When the human corrects or overrules the same
  decision class `>= 2` times, proactively propose adding or tightening a
  principle in `docs/PRINCIPLES.md`.
- When overruled in a task, ask whether the exception was one-off or a rule
  change; if a rule change, amend the existing principle rather than stacking
  a duplicate beside it, and re-run Mode C on affected cases.
- Numbers are permanent IDs: never reuse a retired or rejected `P<n>`.
- Append a dated one-line entry with trigger evidence to `## Changelog`.

## Agent Instructions Hook

Once agreed, offer (do not apply without confirmation) one pointer line for
`AGENTS.md` or `CLAUDE.md`:

```text
Decisions: read docs/PRINCIPLES.md before choosing between approaches, and cite the governing P<n>.
```

## Hard Check

Run the stdlib-only checker after writing or editing the principles file:

```sh
python3 <skill-dir>/scripts/check_principles.py <project-root>
```

You may also pass an explicit file path and `--strict` to treat warnings as
failures. Fix every `ERROR` before finishing, and address or explain each
`WARNING`.

## Related Skills

- `project-goals`: measurable project and subsystem targets with baselines and
  guardrails.
- `empirical-research`: tests new asks and proposals against these principles
  and goals with cheap falsifying evidence.
- `tech-writing`: drafts and tightens long-form ADRs, RFCs, and design docs.
- `design-doc-mermaid`: architecture diagrams and design doc templates.
