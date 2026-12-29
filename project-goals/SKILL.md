---
name: project-goals
description: >-
  Define, re-measure, and judge progress against a project's overall and
  subsystem success metrics with dated baselines, executable commands, targets,
  and guardrails (docs/GOALS.md, reusing root GOALS.md if present). Use when
  defining what success looks like, tracking subsystem health, checking whether
  a change improved metrics, or re-measuring baselines (项目目标, 成功指标,
  子系统指标, 基线与护栏, 复测指标). Not for value tradeoffs (use
  design-principles) or testing new feature proposals (use empirical-research).
license: MIT
---

# Project Goals

"Make it better" gives an agent nothing checkable. A goal with a reproducible
command, a dated baseline, a target, and a guardrail lets agents separate real
progress from activity without asking a human to eyeball results.

## Core Contract

Every active goal must specify:

- **Metric:** A user or system outcome, not an activity or vanity count.
- **Command:** An exact, repeatable command or query anyone can re-run.
- **Baseline:** The measured value plus ISO date (`YYYY-MM-DD`) and spread if
  noisy, or `not measured` with the smallest step needed to instrument it.
- **Target:** A concrete threshold (with milestone if applicable) or `open`.
- **Guardrail:** What must not degrade while chasing the target, ideally with
  its own check command.

Every subsystem goal must also specify **Serves:** naming the project-level
`G<n>` goal that suffers if the subsystem degrades.

## Canonical Artifact Location

- Reuse an existing `docs/GOALS.md` or root `GOALS.md` in place.
- When creating a new file, default to `docs/GOALS.md` (mirroring root
  `PRINCIPLES.md` only if the project explicitly keeps canonical files at root).
- Keep the file concise (under ~100 lines).

## Platform Terminology

- **Parent:** The main agent that inspects the repo, agrees goals with the
  human, executes every measurement command and sensitivity test, and runs
  `check_goals.py`.

### Harness Mapping (`opencode` / `agy`)

- **`opencode`:** `read` for file inspection; `shell` for measurement commands,
  sensitivity checks, and `check_goals.py`.
- **`agy` (Antigravity):** `read_file` for file inspection; `run_command` for
  all measurement commands, sensitivity checks, and `check_goals.py`. Read-only
  subagent sandboxes cannot execute shell without user namespaces, so the
  parent runs every command directly.
- **Temp directory:** `/tmp/opencode/project-goals/` in `opencode`,
  `/tmp/agy/project-goals/` in `agy`, otherwise `$TMPDIR/project-goals/`. Run
  scratch sensitivity checks there, never inside the target repo.
- Pass absolute paths whenever a path crosses a tool boundary.

## Operating Modes

Read [references/template-and-rubric.md](references/template-and-rubric.md)
before creating or restructuring `GOALS.md`.

### Mode A: Define (no `GOALS.md` yet, or redesign requested)

1. **Read the project first:** Inspect `README.md`, existing principles,
   `git log` (reverts and declined work show what must not regress), entry
   points, tests, benchmarks, CI, and logs. Privately list:
   - who uses the project and what they can accomplish when it works;
   - failure-isolated subsystems (importer, query planner, auth — not folders);
   - commands that already output numbers.
2. **Agree four items:** Ask one question at a time, each with a best guess:
   - **Outcome:** One sentence describing user success (no feature names).
   - **Top measures:** 1-3 numbers that prove the outcome moved.
   - **Priority:** Which goal wins when two pull apart.
   - **Not goals:** Tempting work an agent should not chase here.
   If no human is available, write the draft with `Draft, not agreed yet`, mark
   unconfirmed targets `proposed`, and list the open questions at the end.
3. **Assign subsystem metrics and guardrails:** For each load-bearing
   subsystem, finish: *if this part worsened, `G<n>` would suffer because...*
   Omit parts with no link to the outcome and note them under `Not Goals` or in
   a one-line omission note. Pair every target with a guardrail (`A..Z` or
   explicit check).
4. **Measure every command live and test sensitivity:**
   - Run every command now and record the printed output and ISO date. Never
     record an imagined or unexecuted number.
   - Repeat noisy timings or nondeterministic checks at least 3 times; record
     median and spread.
   - In a scratch copy under the temp directory, verify each metric/guardrail
     can move when broken or improved. A check that returns the same value
     either way measures nothing.
   - If a metric cannot be measured yet, write `not measured` and name the
     smallest instrumentation step.
5. **Write `GOALS.md`, run the checker, and offer hook:** After confirmation,
   offer (do not auto-edit) one pointer line for `AGENTS.md` or `CLAUDE.md`:
   `Goals: read docs/GOALS.md; name the G<n> a change serves and re-run its command.`

### Mode B: Re-measure (default when `GOALS.md` exists)

1. Run every `Command` and guardrail check verbatim. If a command fails or
   disappeared, report it and fix the command rather than faking a number.
2. Compare against recorded baselines and `## History`. For timings, treat the
   previous History range as the usual spread; if today falls outside it,
   compare against the prior commit on the same machine if safe.
3. Update `Baseline` (or current reading with today's date) and append one
   dated line to `## History` only if code or data changed.
4. Report:
   - metrics moving beyond usual spread;
   - any guardrail regression;
   - the subsystem farthest from its target and failing cases;
   - saturated metrics needing harder test cases.
   Do not alter human-agreed targets or project-level goals unilaterally.

### Mode C: Judge a Change

- Before changing code, name the `G<n>` goal(s) served (or state `none`
  honestly for cleanup/exploration).
- After changing code, report before/after readings and guardrail status using
  the exact commands from `GOALS.md`.
- If a change moves the target metric but breaks a guardrail, treat it as not
  done and escalate using `design-principles`.
- Retire achieved goals visibly by moving them to `## Met Goals` with date and
  final value. Never reuse retired `G<n>` IDs.

## Hard Check

Run the stdlib-only checker after creating or updating `GOALS.md`:

```sh
python3 <skill-dir>/scripts/check_goals.py <project-root>
```

Optional flags: `--strict` (warnings fail), `--max-age-days 90`,
`--today YYYY-MM-DD`. Fix every `ERROR` and address or explain each `WARNING`.

## Related Skills

- `design-principles`: durable decision rules for resolving conflicts between
  goals and tradeoffs.
- `empirical-research`: evaluates new asks against both principles and goals
  before building.
- `postgres-review` / `security-audit`: specialized subsystem diagnostics
  that supply concrete baseline and guardrail commands when relevant.
