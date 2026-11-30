# Document Blueprints

Select exactly one primary document type before drafting. Keep each document scoped to its
reader goal; link out instead of folding another document type into the same section.

## 1. Document Classification Matrix

| Primary Type | Reader Goal | Must Include | Must Exclude |
| :--- | :--- | :--- | :--- |
| System / Architecture Design (RFC / Tech Spec) | Evaluate feasibility, risks, and implementation plan | Summary/Decision, Goals/Non-Goals, Data Flow, Detailed Design, Alternatives, Failure Modes, Milestones | Line-by-line user tutorial, promotional background essays |
| Architecture Decision Record (ADR) | Understand why a specific technical choice was made | Status, Context, Decision, Options Considered, Consequences | Full system walkthrough, unrelated future roadmap |
| Research Report / Technical Evaluation | Decide between options or assess feasibility from evidence | Conclusion/Boundary, Methodology, Verified vs. Claimed Evidence, Comparative Matrix, Gaps, References | Generic industry hype (`趋势展望`), unattributed claims, hidden test conditions |
| Incident Postmortem | Understand what failed, why, and what changes prevent recurrence | Summary, Impact, Timeline with time zone, Trigger vs. Root Cause, Detection and Response, Action Items with owners | Blame on individuals, speculation presented as confirmed cause, vague actions (`加强监控`) |
| Tutorial (Diataxis) | Learn by completing a guided, working first example | Prerequisites, reproducible steps, expected checkpoints | Deep design rationale, exhaustive parameter tables, alternative branches |
| How-to Guide (Diataxis) | Solve a specific real-world operational task | Preconditions, ordered actionable steps, verification command | Beginner theory, full architecture history, unrelated flag dictionaries |
| Reference (Diataxis) | Look up exact behavior, APIs, schemas, or config keys | Deterministic specs, types, defaults, constraints, error codes | Narrative opinions, step-by-step onboarding lessons |
| Explanation (Diataxis) | Understand why the system works as designed | Mental models, component interactions, trade-offs, boundaries | Copy-paste CLI recipes, raw config dictionaries |
| README | Orient in 2 minutes and route to deeper docs | Scope, Quick Start, Directory/Doc Index, Runtime Requirements | Full RFC specs, exhaustive API docs, changelog dumps |

---

## 2. Blueprint: System Design / Architecture Design (RFC / Tech Spec)

Use this structure when designing a service, storage schema, protocol, or cross-team change.
Use Chinese section headings when writing in Chinese (e.g., `1. 摘要与决策`, `2. 背景、目标与非目标`).
When the user has not supplied alternatives, risks, or capacity numbers, propose them marked
`[待确认]` or leave `[待补充: ...]`; never present them as decided or measured.

### Metadata Block

Include at the top: `Status (Draft / In Review / Approved / Superseded)` | `Owner` | `Date` |
`Reviewers` | `Related Docs`.

### Required Sections

1. **Summary and Decision (BLUF):** State the problem, proposed architecture, and key
   trade-off in 3–6 sentences. A reviewer reading only this section must know what changes
   and why.
2. **Context, Goals, and Non-Goals:**
   - **Context:** Concrete bottleneck, constraint, or requirement (include baseline numbers or
     mark `[待补充: 基线数据]`).
   - **Goals:** Measurable or testable outcomes.
   - **Non-Goals:** Explicit exclusions to prevent scope creep during review.
3. **Architecture and Data Flow:**
   - Component boundaries, ownership, and read/write paths.
   - Use a Mermaid diagram (`flowchart` for topology, `sequenceDiagram` for call flows,
     `stateDiagram-v2` for lifecycle transitions) whenever components interact across network
     or process boundaries.
4. **Detailed Design:**
   - **APIs / Contracts:** Request/response schemas, idempotency keys, error semantics.
   - **Data Model / Storage:** Schema, indexes, partitioning, retention/TTL, migration path.
   - **Key Flows and Invariants:** Consistency guarantees (strong vs. eventual), ordering,
     concurrency control, backpressure, and edge cases.
5. **Alternatives Considered:**
   - Comparative table across candidate designs (complexity, latency/throughput impact,
     failure blast radius, operational cost).
   - Explicit rejection reason for each non-chosen option.
6. **Reliability, Failure Modes, and Operations:**
   - **Capacity and SLO Assumptions:** QPS, payload size, storage growth, target latency.
   - **Failure Scenarios and Degradation:** Upstream timeout, dependency outage, queue lag,
     split-brain or partial write recovery.
   - **Observability:** Key metrics, alert thresholds, structured logs/traces.
   - **Rollout and Rollback:** Feature flags, dual-write or canary stages, reversible
     rollback steps.
   - **Security and Access Control:** Authn/authz boundaries, sensitive data handling.
7. **Open Questions and Milestones:**
   - Unresolved decisions with owner and target resolution date; phased delivery milestones.

### Design-Doc Anti-Patterns

- Omitting Non-Goals (leaves review scope unbounded).
- Single-option advocacy (no alternatives table or concrete rejection reasons).
- Hand-waving failure modes (`"通过高可用集群保障稳定性"` without timeout, retry, or fallback behavior).
- Burying open questions inside narrative paragraphs instead of a dedicated table or list.

---

## 3. Blueprint: Architecture Decision Record (ADR)

Keep ADRs short (typically 1–2 pages) and immutable once accepted (supersede rather than
silently overwrite history).

1. **Metadata:** `ADR-NNN` | `Status (Proposed / Accepted / Superseded by ADR-XXX)` | `Date` | `Deciders`.
2. **Context:** The technical force, constraint, and requirement forcing a choice now.
3. **Decision:** One direct statement of what the team commits to do.
4. **Options Considered and Trade-offs:** Compact comparison table plus concise pros/cons.
5. **Consequences:**
   - **Positive:** Immediate engineering benefits.
   - **Negative / Cost:** Added complexity, lock-in, or operational burden.
   - **Follow-up Actions:** Concrete tasks or expiration conditions triggering re-evaluation.

---

## 4. Blueprint: Research Report / Technical Evaluation

Use this structure for technology selection, feasibility studies, and benchmark
evaluations. Use the Postmortem blueprint (Section 5) for incidents.

### Required Sections

1. **Executive Conclusion and Recommendation (BLUF):**
   - Lead with the direct conclusion or choice, the applicability boundary (when the
     recommendation holds and when it flips), and the cutoff date / tested versions.
2. **Research Scope, Criteria, and Methodology:**
   - Decision questions answered, evaluation criteria with weights or pass/fail gates, and
     how data was collected (local benchmark, source-code inspection, or vendor docs).
3. **Evidence and Findings:**
   - Explicitly distinguish **verified primary observations** (local reproduction, source read,
     measured benchmark with hardware/dataset specs) from **secondary/vendor claims** (docs,
     blog posts, release notes). Keep uncertainty intact (`"实测于 v2.4"` vs. `"官方文档声称"`).
4. **Comparative Matrix:**
   - Side-by-side table using concrete values, boolean capabilities, or observable behaviors.
   - Do not use undefined subjective ratings (`高 / 中 / 低`, `优 / 良`) unless defined by a
     numeric rubric in Section 2.
5. **Risks, Trade-offs, and Unverified Gaps:**
   - What breaks at scale, migration or licensing risks, and items not yet tested
     (`[待验证: ...]`).
6. **Next Steps / Verification Plan:**
   - Concrete POC tasks, owner, and exit criteria needed before production adoption.
7. **References:**
   - Exact versions, commit hashes or access dates, and source links.

### Research-Report Anti-Patterns

- Using the `"背景 -> 现状 -> 趋势 -> 未来展望"` essay template.
- Vague attribution (`"业界普遍认为"`, `"多数团队反馈"`) without sources.
- Missing version numbers, hardware specs, or date cutoffs on benchmarks.
- Presenting vendor marketing claims as verified engineering facts.

---

## 5. Blueprint: Incident Postmortem

Write postmortems blameless: describe system and process conditions, not individual fault.
Every timestamp, impact number, and cause must come from the user's material, logs, or
monitoring; mark anything else `[待补充: ...]` or `[待确认]`.

### Metadata Block

`Severity` | `Status (Draft / Reviewed / Actions Closed)` | `Incident Window (start–end, with
time zone)` | `Owner` | `Authors` | `Related Tickets`.

### Required Sections

1. **Summary (BLUF):** What failed, user-visible impact, duration, and current status in
   3–5 sentences.
2. **Impact:** Affected users, requests, or tenants; error rate or SLO budget consumed; data
   loss or corruption (state `none observed` only if the source confirms it).
3. **Timeline:** Table of `Time (TZ) | Event | Source (alert, log, chat)`, covering trigger,
   detection, escalation, mitigation, and resolution.
4. **Trigger, Root Cause, and Contributing Factors:**
   - **Trigger:** The change or event that started the incident.
   - **Root Cause:** The underlying condition that let the trigger cause impact.
   - **Contributing Factors:** Conditions that widened impact or delayed recovery.
   - Label unconfirmed hypotheses `[待确认]`; never merge them with confirmed causes.
5. **Detection and Response:** How the incident was detected, time to detect and time to
   mitigate, and what helped or slowed the response.
6. **Action Items:** Table of `Action | Type (Prevent / Detect / Mitigate) | Owner | Due |
   Tracking Link`. Each action must be specific and verifiable.
7. **Open Questions:** Unresolved items with owners.

### Postmortem Anti-Patterns

- `人为失误` / `human error` as the root cause (ask what allowed the error to cause impact).
- Naming or blaming individuals.
- Vague actions (`加强监控`, `提高意识`) with no owner, metric, or due date.
- Timelines without a time zone, or with gaps around detection and mitigation.

---

## 6. Blueprint: Diataxis Engineering Docs and README

| Type | Structure Template | Strict Exclusion Rule |
| :--- | :--- | :--- |
| **Tutorial** | Objective (what you will build) -> Prerequisites -> Sequential Steps with Expected Output -> Next Links | Do not branch into production tuning, edge-case flags, or architecture debates |
| **How-to Guide** | Goal & Preconditions -> Actionable Steps (command + intent) -> Verification -> Troubleshooting (common failures only) | Do not teach basic concepts from scratch; link to Explanation or Reference |
| **Reference** | Summary -> Syntax / Endpoint / Schema -> Parameter Table (`Name`, `Type`, `Default`, `Required`, `Description`) -> Constraints & Error Codes -> Minimal Example | Do not include narrative essays or multi-step workflow coaching |
| **Explanation** | Scope & Core Question -> Mental Model / Mechanism -> Design Rationale & Trade-offs -> Boundaries & Misconceptions | Do not embed full copy-paste CLI runbooks or complete API field dictionaries |
| **README** | 1-sentence Value & Scope -> Prerequisites -> Minimal Quick Start (<= 5 steps) -> Doc Index (links to Tutorial/How-to/Reference/Design) -> Support/License | Do not duplicate full Reference tables or design specs inline; keep as an entry router |
