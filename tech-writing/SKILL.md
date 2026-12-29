---
name: tech-writing
description: >-
  Draft, structure, and de-AI-ify engineering documents, primarily in Chinese with
  occasional English. Use when writing or reviewing system design docs (系统设计, 架构设计,
  设计文档, RFC, ADR), research reports (调研报告, 技术调研, 选型评估, 可行性分析, 评测报告),
  incident postmortems (故障复盘, postmortem), or engineering docs (技术文档, README,
  操作指南, API/配置参考, 原理解析), or when asked to polish or remove AI traces from
  technical prose (去 AI 味, 去套话, 润色技术文档, 审校技术文档, de-slop, tighten technical
  prose). Produces restrained, neutral, high-density engineering prose; not for
  marketing copy or casual social posts.
---

# Tech Writing: Drafting and De-AI Audit for Engineering Docs

Write and revise engineering documents that lead with conclusions and contain only
content the author can verify. Drafting and de-AI tightening run as separate passes so
editing for style never changes engineering facts.

## Operating Modes and Language Policy

- **Mode A (Draft):** Creating a new document, turning code or notes into a doc, or
  restructuring an existing draft. Run Pass 1, then Pass 2.
- **Mode B (Review / De-AI Edit):** Polishing, tightening, or removing AI traces from an
  existing draft. Run Pass 2 only; keep the original structure and technical claims unless
  the user asks for restructuring.
- **Language:** Match the user's or source document's language (default: Chinese). Keep
  English technical terms, identifiers, commands, and product names where translation loses
  precision (introduce `中文（English）` once if it helps, then use one form consistently).

## Technical Content Preservation Red Line (Non-Negotiable)

1. Never alter code blocks, CLI commands/flags, config keys, API paths, schema or symbol
   names, verbatim error outputs, version numbers, or measured metrics.
2. Never change certainty or scope qualifiers. Keep hedges such as `"在 X 条件下可能触发"`,
   `"estimated"`, `"observed under workload Y"`, and `"unverified"` intact; never turn a
   hypothesis or bounded observation into an absolute claim, or a stated result into an intent.
3. Pass 2 and Mode B edits remove or rephrase; they never add facts. Do not introduce
   causes, comparisons, actors, conditions, or recommendations that the source does not state.
4. Never fabricate benchmarks, metrics, incident details, decisions, or citations. When
   required material is missing, insert `[待补充: ...]` (English: `[TBD: ...]`). An
   unsupported effect claim in the source stays and gets a `[待补充: 支撑数据]` marker;
   delete only filler that carries no technical claim.
5. Analysis you contribute while drafting (candidate alternatives, risk hypotheses,
   suggested thresholds) must be marked `[待确认]` (English: `[To confirm]`) until the user
   accepts it. Never present it as a team decision or an observed fact.
6. Never add conversational banter, forced persona, rhetorical hype, motivational closings,
   or emoji.

## Core Rules

1. **Classify before writing:** Pick one primary document type (`System/Architecture
   Design`, `ADR`, `Research Report`, `Postmortem`, one Diataxis type: `Tutorial`,
   `How-to`, `Reference`, `Explanation`, or `README` as an index). Follow its blueprint in
   `references/doc-blueprints.md`. Keep tutorials, parameter tables, and design rationale in
   separate sections or documents.
2. **Conclusion first (BLUF):** Open the document, each major section, and each decision
   with the conclusion, recommendation, or direct answer; context and derivation follow.
3. **Trade-offs and boundaries:** Designs state Goals / Non-Goals, rejected alternatives
   with reasons, and failure modes. Research reports separate verified facts from
   evaluation and state where each recommendation applies. If the user has not supplied an
   item, keep the section and either insert `[待补充: ...]` or propose content marked
   `[待确认]` (Red Line 5). Never fill a template with invented material.
4. **Evidence over adjectives:** Replace empty qualifiers (`高性能`, `极佳扩展性`, `无缝集成`,
   `robust`, `seamless`) with mechanisms, constraints, numbers, or config/code references.
   Without data, describe the mechanism plainly. Apply a plain-language mechanism test to
   core explanations: if stripping jargon leaves `input -> action -> result` unclear,
   rewrite plainly (or insert `[待补充: 具体机制]` when the source omits it).
5. **Short sentences and active voice:** In Chinese, aim for 25 characters or fewer per
   clause and split sentences longer than 40; replace empty support verbs (`进行/做出/开展/实现`
   + nominalized verb) with the direct verb; remove double negatives. In English, use active
   voice, positive form, and no needless words.
6. **One term per concept:** Keep one name for each service, component, or metric; do not
   rotate synonyms (`该服务 / 此模块 / 本组件`) for variety. Expand acronyms on first use.
7. **No AI structural tics:** Cut rhetorical binary contrasts (`不是 X，而是 Y` / `It's not X,
   it's Y`) used for emphasis, but keep genuine technical contrasts that correct a real
   misreading (`瓶颈不是 CPU，而是磁盘 IO`). Also cut padded lists of three, throat-clearing
   openers (`值得注意的是`, `Here's the thing`), trailing summary tails (`从而显著提升了……` /
   `..., ensuring seamless scalability`), and `总结与展望` endings.
8. **Prose, tables, and lists by role:** Paragraphs carry reasoning and trade-offs; tables
   carry multi-attribute comparisons; lists carry enumerable items or ordered steps. Do not
   break prose into stacked `- **Bold Label:** ...` bullets.
9. **Chinese-English typography:** One half-width space between Chinese and Latin letters or
   inline code; full-width punctuation in Chinese prose, half-width in English and code;
   Arabic numerals for counts, versions, and metrics; a space before numbers with Latin units
   (`20 ms`, `32 GB`); no skipped heading levels. Details: `references/style-zh-en.md`.

## Two-Pass Workflow

### Pass 1: Structure and Draft (Mode A)

1. Confirm document type, audience, language, and scope. If the type or a critical scope
   boundary is unclear, ask briefly or state your assumptions at the top of the reply.
2. Read `references/doc-blueprints.md`; read `references/style-zh-en.md` when syntax or
   typography questions come up.
3. For system designs, architecture specs, research reports, and postmortems longer than
   about one page, present a section outline and stop until the user confirms it. Skip the
   outline when the user asks for direct output or the document is short.
4. Draft for technical completeness: data flows, state and consistency semantics, failure
   modes, capacity assumptions, and explicit `[待补充]` / `[待确认]` markers.

### Pass 2: De-AI and Tightening Audit (After Pass 1; Entry Point for Mode B)

1. Read `references/de-ai-review.md`.
2. **Isolate when possible:** For long documents (roughly 1,500+ Chinese characters or
   800+ English words) in a harness with subagents, hand Pass 2 to a fresh subagent. Give it
   the draft, the Red Line section above, and the full text of `references/de-ai-review.md`
   (subagents may not be able to read this skill folder). Compare its output with the draft
   and revert any change to facts. Without subagents, run Pass 2 in the same turn.
3. Freeze facts. Edit only wording, density, rhythm, terminology, and typography; check each
   change against the Red Line.
4. **Run the lint script** on the saved Markdown file (standard library only; on Windows use
   `python` instead of `python3`):
   `python3 <skill-dir>/scripts/lint.py <file.md>`
   Fix every `error`. Judge each `warning` in context, since some flagged phrases are
   legitimate. If scripts cannot run, apply the same checks from `references/de-ai-review.md`
   by hand.
5. **Score** with the quality gate in `references/de-ai-review.md`. Mode A uses all five
   dimensions (pass: `>= 40/50`, each `>= 7`). Mode B skips Structure (pass: `>= 32/40`,
   each `>= 7`). Revise until passing. Deductions caused only by missing material are not
   fixed in Pass 2; report them as gaps.
6. **Deliver:** Do not print the scorecard unless asked. Mode A: the document plus a gap list
   (every `[待补充]` and `[待确认]`, which the lint output also lists). Mode B: revised text,
   3–5 bullets on substantive edits, and the gap list. When the user wants review comments
   instead of a rewrite, use the diff-audit table in `references/de-ai-review.md`.

## Style Anchors (Before / After)

Each After uses only facts present in its Before. Unsupported claims keep a placeholder;
filler without technical content is deleted.

### 1. System Design (ZH)

<!-- lint-ignore-start -->
- **Before:** 我们不仅对缓存层进行了深度重构，而且赋能网关在 Redis P99 延迟超过 `50 ms` 时无缝降级到本地 LRU 缓存，降级窗口为 `10 s`（强一致性接口除外），从而显著提升了系统的高并发稳定性。
<!-- lint-ignore-end -->
- **After:** 本次重构了缓存层。Redis P99 延迟超过 `50 ms` 时，网关降级到本地 LRU 缓存，降级窗口为 `10 s`；强一致性接口不降级。该改动提升了高并发下的稳定性（[待补充: 改动前后的错误率或延迟数据]）。
- **Edits:** Removed `不仅……而且……`, `赋能`, `无缝`, `深度`, and the `从而` tail. The stability claim stays with an evidence marker; `显著` returns only if the data supports it.

### 2. Research Report (ZH)

<!-- lint-ignore-start -->
- **Before:** 值得注意的是，业界普遍认为向量数据库具有广阔前景。经过全面深入的对比，在 `10M` 条 `768` 维向量的测试中，方案 A 的查询延迟表现卓越，优于方案 B，但在跨机房部署方面尚有局限，未来可期。
<!-- lint-ignore-end -->
- **After:** 在 `10M` 条 `768` 维向量的测试中，方案 A 的查询延迟低于方案 B（[待补充: P99 实测值与测试参数]），但跨机房部署存在限制（[待补充: 具体限制]）。
- **Edits:** Deleted the unattributed `业界普遍认为` sentence and `未来可期`, which carry no technical claim. `表现卓越` became the plain comparison the source supports.

### 3. Engineering Doc / How-to (ZH)

<!-- lint-ignore-start -->
- **Before:** 当在生产环境中出现由用户发起的配置变更未能被下游节点及时同步的情况时，运维人员并非无法通过手动触发全量拉取来解决这一问题：
  - **操作步骤：** 执行命令 `syncctl pull --force` 进行强制同步。
<!-- lint-ignore-end -->
- **After:** 生产环境中，用户发起的配置变更未及时同步到下游节点时，运维人员可以手动触发全量拉取：

  ```bash
  syncctl pull --force
  ```

- **Edits:** Removed the nested `……的情况时` modifier, the double negative `并非无法`, and the single-item bold-label list. The command is unchanged.

### 4. System Design / RFC (EN)

<!-- lint-ignore-start -->
- **Before:** It's not just a queue replacement; it's a paradigm shift in ingestion reliability. By leveraging a Kafka buffer to cap storage writes at `15k QPS` per shard, the pipeline seamlessly decouples producers from storage, ensuring effortless scalability and offset replay when consumers crash.
<!-- lint-ignore-end -->
- **After:** The pipeline replaces its queue with a Kafka buffer. The buffer caps storage writes at `15k QPS` per shard and decouples producers from storage. A crashed consumer replays from its offset. The change improves scalability ([TBD: load-test data]).
- **Edits:** Removed the `It's not X, it's Y` frame, `paradigm shift`, `leveraging`, `seamlessly`, `effortless`, and the trailing `ensuring` clause. The scalability claim stays with an evidence marker.

## Bundled Resources (Progressive Disclosure)

Read reference files on demand rather than loading everything up front:

| Resource | When to Use |
| :--- | :--- |
| [references/doc-blueprints.md](references/doc-blueprints.md) | Mode A Pass 1: choosing the document type and section structure |
| [references/style-zh-en.md](references/style-zh-en.md) | Chinese/English syntax, terminology, and mixed typography questions |
| [references/de-ai-review.md](references/de-ai-review.md) | Pass 2 after drafting, and every Mode B request |
| [scripts/lint.py](scripts/lint.py) | Pass 2 step 4: mechanical checks and placeholder list |
