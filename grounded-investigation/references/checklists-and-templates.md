# Grounded Investigation Checklists and Templates

Load this reference when preparing a Standard brief/debug record, breaking out
of a repeated-failure loop, or dispatching an optional adversarial review.

## Anti-Rationalization Table

| Common excuse / shortcut | Why it fails | Mandatory corrective action |
| --- | --- | --- |
| "The bug is obvious; let me patch it first." | Symptoms mimic familiar bugs; first patch sets a wrong pattern. | Complete Gate 1 (full error + reproduction) and trace the origin first. |
| "I know this library API from memory." | Signatures, defaults, and behaviors drift across versions. | Check the pinned lockfile/manifest and read source or official docs; else mark `[unknown]`. |
| "The file is huge; I will just read the grep line." | Single-line matches miss guards, re-exports, and early returns. | Read the full enclosing function/block and relevant caller path. |
| "Tests passed earlier; I only tweaked one line." | Stale runs prove nothing about the current file state. | Re-run the reproduction command and relevant suite after the final edit. |
| "Compilation/lint succeeded, so the fix works." | Static checks cannot verify runtime behavior or data integrity. | Execute the exact symptom check and inspect actual output and exit code. |
| "One more tweak should make it pass." (after 2 failures) | Two failures sharing one premise indicate the premise is wrong. | Trigger the 2-Strike Premise Breaker before writing another edit. |
| "The subagent reported success." | Summaries omit empty outputs, skipped checks, or wrong fixtures. | Spot-check the actual file, diff, or raw command output directly. |
| "Documentation says X, so the code must do X." | Docs drift silently from implementation. | Treat live code and runtime output as higher truth than docs; flag the mismatch. |

## Red-Flag Language Watchlist

Do not emit these phrases about a fix or claim unless backed directly by a
fresh `[reproduced]` or `[observed]` receipt in this turn:

- `should work` / `should be fixed`
- `probably fixed` / `likely resolved`
- `looks correct` / `appears to pass`
- `I am confident` / `definitely caused by` (without ruling out rivals)
- `must be X` (when X was inferred rather than tested)

Replace with exact evidence or mark `[inferred]` / `[unknown]`.

## Output Templates

### Light Format (Narrow Question or Simple Localized Bug)

```markdown
**Bottom line:** <Direct answer or root cause + fix status.> (Confidence: <high | medium | low | insufficient-evidence>)

- [observed] `<path:line or URL + version>` -> <exact fact>
- [reproduced] `<command>` (exit `<code>`) -> <key output>
- [inferred] <explicit deduction, if any>
- [unknown] <unverified item + what is needed, or none>

**Verification / caveat:** <fresh post-edit check result, or scope limit>
```

### Standard Format - Mode A (Grounded Investigation Brief)

```markdown
## Question and Scope
<One sentence: exact question to settle and the decision it serves.>

## Bottom Line
<Direct answer with confidence: high | medium | low | insufficient-evidence.>

## Evidence Table
| Claim | Tag | Source / Command | Observed Detail |
| --- | --- | --- | --- |
| <material claim> | `[observed]` / `[reproduced]` | `<path:line or command + exit code>` | <exact fact/output> |

## Inferences (kept separate from facts)
- [inferred] <reasoning tied to the table above>

## Disconfirming Check
- **Strongest counter-case:** <version mismatch, missing caller, edge case, or conflicting source>
- **Check run:** <what was checked and whether it narrowed, weakened, or preserved the conclusion>

## Unknowns and Limits
- [unknown] <what could not be checked in this environment and the exact step needed to settle it>
```

### Standard Format - Mode B (Grounded Debug Record)

```markdown
## Symptom and Reproduction
- **Symptom:** <exact observed behavior vs expected behavior>
- **Repro command:** `<exact command>` (exit `<code>`) -> `<redacted key output>`
- **Recent changes:** <relevant VCS diff/commits, or `not available (no VCS)`>

## Boundary and Ranked Hypotheses
| # | Hypothesis (If X, then changing Y causes Z) | Test run | Verdict |
| --- | --- | --- | --- |
| H1 | <prediction> | <single-variable check> | confirmed / ruled out / inconclusive |
| H2 | <prediction> | <single-variable check> | confirmed / ruled out / inconclusive |

## Root Cause and Evidence Chain
- [observed] `<path:line>` -> <exact defect origin>
- [reproduced] `<command>` -> <failure evidence>
- [inferred] <causal link if any>
- **Plain-language causal check:** <2-3 plain sentences: input -> failing step -> why fix works>

## Fix and Cleanup
- **Change:** <minimal root-cause fix and why it is not a symptom patch>
- **Probe cleanup:** confirmed zero remaining `[DEBUG-<tag>]` markers and scratch files deleted.

## Fresh Verification
- **Original repro:** `<command>` (exit `0`) -> `<key output>`
- **Regression / suite:** `<command>` (exit `<code>`) -> `<pass/fail counts>`
- **Residual risks / [unknown]:** <anything untested in this environment>
- **Compounding note (if >= 2 recurrences):** <proposed guard/rule, or n/a>
```

## 2-Strike Premise Circuit Breaker Template

Use immediately after 2 consecutive failed attempts that share an assumption:

```markdown
## Circuit Breaker Triggered
- **Failed attempts:** (1) <what changed + result> (2) <what changed + result>
- **Shared premise:** <one sentence both attempts silently assumed>
- **Direct premise test:** <observation/command that differs if the premise is false>
- **Result:** <premise confirmed / falsified / [unknown]> -> <next path or escalate at 3 strikes>
```

## Optional Adversarial Audit Subagent Prompt (High-Stakes Mode A)

Dispatch only when an isolated read-only subagent is available and the
conclusions carry high cost if wrong. Otherwise run the same attack inline and
state that no independent review pass ran.

```text
You are a skeptical read-only reviewer. You share no prior context with the
researcher. Do not modify files or run destructive commands. Do not access the
repository unless explicitly permitted below; evaluate only the evidence
provided and flag missing primary proof.

Attack each material conclusion:
1. Unsupported jump: which claims lean on memory or [inferred] links disguised as facts?
2. Source mismatch: are any docs/citations older than, narrower than, or contradicted by the claim?
3. Missing disconfirming case: what edge case, alternate caller, or counter-evidence was skipped?
4. Confidence check: downgrade any conclusion whose confidence exceeds its evidence.

Return concise findings per conclusion: survived / narrowed / weakened / rejected, plus the exact gap.

## Question
<question>

## Draft Conclusions and Evidence
<paste draft brief>
```
