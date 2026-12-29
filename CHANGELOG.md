# Changelog

## Unreleased

### 9-principle refinements (6 self-authored skills)

- `grounded-investigation`：在 Mode B Gate 4 增加费曼大白话因果自检（`input -> failing step -> why fix works`）与同类缺陷复发 `>= 2` 次的复利固化提示（同步更新 `references/checklists-and-templates.md`）。
- `design-principles`：在 Mode C 盲测校准中增加规则消融检查（零引用且删去不降命中率的规则建议删减/锐化；反复漏守的规则建议升级为机械校验/Hook）；在 Mode D 明确同类纠正 `>= 2` 次的修订触发阈值（同步更新 `references/template-and-rubric.md`）。
- `empirical-research`：在 Step 2 桌面核查与笔记模板中显式加入奥卡姆剃刀检查（先确认能否通过复用现有模块/技能或删减复杂度解决）。
- `homework-review`：当手册 `>= 4` 页或含重绘 SVG 图形时，将 PNG 渲染视觉交叉核对（优先干净只读子代理）升为默认步骤；删去 `SKILL.md` 中与 `references/image-analysis.md` 和 `references/layout-rules.md` 重复的说明以精简主入口。
- `tech-writing`：在 Core Rule 4 与 `references/de-ai-review.md` 的 Pass 2 契约中增加机制段去黑话测试（剥离术语后仍须看清 `input -> step -> outcome`，缺失则标 `[待补充: 具体机制]`）。
- `postgres-review`：在 Step 6 报告模板顶部增加 3 行 `Executive Summary`（最高风险、影响面、首要动作），落实金字塔结论前置。

### 9-principle upgrades (tianji-business-search, daily-finance, baoyu-translate, guizang-ppt-skill, design-doc-mermaid)

- `tianji-business-search`：取消“不标注来源”反模式，恢复并强化来源与采集日期必标、高风险至少 2 源交叉核验与三态区分（`[已核实]` / `[推断]` / `[未查证]`）；报告改为核心结论与风险评级前置；移除无效的 `~/.workbuddy` 本地脚本路径。
- `daily-finance`：强制仅输出本轮实抓条目并保留来源与时间，抓取失败明确列出不脑补；将写死的 `web_fetch` 伪代码改为环境无关的检索/抓取降级策略；去除彩色 emoji 与装饰性分割线。
- `baoyu-translate`：首次缺少 `EXTEND.md` 且意图明确时改为 80/20 默认直通不阻塞；长文 `>= 3` 块时增加 Chunk 1 + 术语表小样预览门禁；Refined 模式 Step 4 审校（`04-critique.md`）改为优先交给独立只读子代理交叉核对（同步更新 `references/refined-workflow.md`）。
- `guizang-ppt-skill`：将类名、版式表、图片比例、字号阶梯、必查清单与设计哲学下沉至 `references/style-rules-detail.md`，主入口 `SKILL.md` 大幅瘦身（保留上游来源声明）；删去不适用的上游 `git fetch` 更新步骤与主题表 emoji；Step 1 改为 80/20 关键 2 项澄清；`>= 6` 页增加 3 页小样预览门禁，并强调独立视觉核对。
- `design-doc-mermaid`：大幅精简主入口 `SKILL.md`（删去冗余目录、重复示例与失效 MCP 名称）；移除默认强制插入 emoji 的冲突规则，改为纯文本标签默认；新增代码生图实读锚定规则与单图单问题（奥卡姆剃刀）约束，保留全部有效指南、模板、脚本与投递矩阵链接。

### grounded-investigation

- 新增纯 Markdown、零运行时依赖且仓库/Harness/环境无关的通用防幻觉技能 `grounded-investigation`（MIT 原创，综合 `obra/superpowers`、`ychampion/ystack`、`alamops/skills`、`asteasolutions/ai-toolkit` 与 `cursor/plugins` 的有效机制，未照搬原文）：
  - 四条硬门禁：真值层级优先、四态证据分栏（`[observed]` / `[reproduced]` / `[inferred]` / `[unknown]`）、无根因禁修与 2 次前提熔断（3 次停手升级）、最终改动后鲜活验证。
  - 双模式与自适应详略：Mode A 严谨调研与 Mode B 根因 Debug；按复杂度输出 Light 或 Standard 结构，无 shell/网络/VCS/子代理时显式降级。
  - 附 `references/checklists-and-templates.md`（反合理化拦截表、禁用措辞清单、分级输出模板、熔断模板与可选反证子代理提示词）及中文 `README.md`。
- 将 `grounded-investigation` 纳入 `scripts/validate_skills.py` 的 `STRICT_PLAIN_TEXT_SKILLS` 检查。
- 更新根目录 `README.md` 技能目录（共 33 个可移植技能）、校验说明与许可来源说明。

### design-principles, project-goals, empirical-research

- 新增 3 个原创自研工程决策元技能（MIT），思路受 `@poteto` 三元技能框架启发，并融合社区实现的关键机制（未照搬原文）：
  - `design-principles`：4 模式（挖掘起草、决策应用、防泄题盲测校准 eval、人类审批修订），默认维护 `docs/PRINCIPLES.md`（根目录已有时就地复用），附 `scripts/check_principles.py` 与 `tests/selftest.py`。
  - `project-goals`：3 模式（定义、复测、变更前后对照），默认维护 `docs/GOALS.md`（根目录已有时就地复用），强制指标/命令/带日期基线/目标/护栏及子系统 `Serves:` 溯源，附 `scripts/check_goals.py` 与 `tests/selftest.py`。
  - `empirical-research`：6 步闭环（可证伪命题、原则与目标桌面核查、预登记阈值、6 级最低成本证伪、强制反向挑战、唯一裁决落盘），维护 `docs/research/YYYY-MM-DD-<slug>.md`，附 `scripts/check_research.py` 与 `tests/selftest.py`。
- 扩展 `scripts/validate_skills.py`，对新增 3 个技能同步启用零 emoji 与零装饰符号检查。
- 更新根目录 `README.md` 技能目录（共 32 个可移植技能）、校验说明与许可来源说明。

### postgres-review

- Added a self-authored `postgres-review` skill distilled from `timescale/pg-aiguide` (commit `1aef6e4`, Apache-2.0: `design-postgres-tables`, `postgres-database-migration`, `schema-exploration`) and `supabase/agent-skills` (commit `c9be0e9`, MIT: `supabase-postgres-best-practices` rule files), with both upstream notices kept in `postgres-review/NOTICE`.
- `SKILL.md` defines an eight-step review workflow (project rules first, connection discovery, read-only session, evidence, checklist, statistics, P1-P3 report, verified optimization), SQL-script conventions, guardrails, and an `opencode` / `agy` harness mapping.
- `references/` holds `design-checklist.md`, the read-only `diagnostics.sql` (checks D01-D20), `exploration.md`, and `migration-safety.md`.
- `tests/selftest.py` runs `diagnostics.sql` against a scratch database seeded with planted violations and asserts that each one is reported; requires only `psql`.
- Updated root `README.md` catalog (24 portable skills) and license attribution.
- Licensed the skill under MIT (`LICENSE`). `references/design-checklist.md`, `references/migration-safety.md`, and `references/exploration.md` stay under Apache-2.0 (`LICENSE.apache-2.0`) because they adapt `timescale/pg-aiguide` content; `NOTICE` documents the split and reproduces both upstream notices.

### security-audit

- Imported `security-audit` from `cloudflare/security-audit-skill` (commit `c1c8a8c`, MIT License): 15 Markdown workflow and domain attack-class guides, `report-schema.json`, zero-dependency Node.js validators (`validate-coverage-ledger.cjs`, `validate-findings.cjs`) with unit tests, and upstream `LICENSE`.
- Added an `opencode` / `agy` harness mapping subsection under `Platform terminology` in `security-audit/SKILL.md`.
- Updated root `README.md` catalog (23 portable skills) and MIT license attribution.

### managing-google-workspace

- Migrated `managing-google-workspace` from `opencode-config/skills/` into `personal-skills` for shared discovery via `~/.agents/skills/`.
- Adapted `SKILL.md`, `references/server-options.md`, and `references/docs-layout-workflow.md` for both `opencode` and `agy` (`call_mcp_tool` / lazy schema lookup, tool availability & permission guards, `workspace-mcp` env inheritance in `agy`, and removal of Claude-only config paths).
- Linked `references/docs-layout-workflow.md` from `SKILL.md` under Google Docs references.

## v2.0.0 — 2026-11-30

### Repository (Portable Skills Hub)

- Converted `personal-skills` into the single source of truth for cross-harness
  portable skills discovered via `~/.agents/skills/` (shared natively by
  `opencode`, `agy`, ZCode, Claude Code, and Codex).
- Migrated 19 general-purpose skills from `opencode-config/skills/`:
  `docx`, `pptx`, `xlsx`, `pdf` (preserving the Chinese `rapidocr` patch),
  `design-doc-mermaid`, `guizang-ppt-skill`, `gcloud`, and 12 `docker-*` skills
  (21 portable skills total alongside `homework-review` and `tech-writing`).
- Added idempotent root `install.sh` (supports `--target`, `--prune-dupes`,
  `--dry-run`, `--unlink`) and `scripts/validate_skills.py` (stdlib-only
  validator checking YAML frontmatter, relative links, host paths, Python syntax,
  and emoji rules across all skills).
- Updated root `README.md` (Chinese skill catalog and portable-skill authoring
  guidelines) and aligned `homework-review/README.md` and `tech-writing/README.md`
  with `~/.agents/skills/` discovery.

## v1.7.0 — 2026-11-30

### homework-review

Hardening fixes and Paseo Docker (`opencode` + `agy`) adaptation:

- **Span-level CJK font gate & hard-fail blank/low-fill QA** (`scripts/check_pdf.py`):
  fixed cross-page false negatives (`seen` checked before `has_cjk`) and false
  positives on Latin monospace fonts on the Chinese parent page by inspecting
  text spans (`page.get_text("dict")` with subset-prefix normalization); enforced
  non-zero exit on blank (`<5%`) and low-fill (`<40%`) pages (`--allow-low-fill`
  added for placeholder template selftests); fixed pixel-scan stride; added a
  `pypdf` + `pdftoppm` + `Pillow` fallback backend when `pymupdf` is absent.
- **Zero-leak rendering & read-only skill dir safety** (`scripts/make_pdf.py`,
  `tests/selftest.py`): font-injected `.render.html` now writes to a temp dir
  and cleans up on failure (`--keep-render-html` for debug); `selftest.py` copies
  `assets/template.html` to a temp dir instead of writing inside `assets/`, and
  smoke-tests `convert_images.py` + `crop_image.py`.
- **Container & cross-platform renderer discovery** (`scripts/render_pdf.js`,
  `scripts/render_browser.py`, `scripts/setup_env.py`): resolves `playwright`
  nested under `@playwright/mcp` and `chrome-headless-shell` under
  `$PLAYWRIGHT_BROWSERS_PATH` (`/opt/playwright`) and `$PUPPETEER_CACHE_DIR`
  (`/opt/puppeteer`); `render_browser.py` uses `Path.as_uri()`; `render_pdf.js`
  replaces stale `render_chrome.sh` hints; `setup_env.py` fixes variable-font
  fallback re-download logic.
- **Image ingestion & cropping** (`scripts/convert_images.py`, new
  `scripts/crop_image.py`): added EXIF orientation normalization and filename
  collision disambiguation (`_2`, `_3`); replaced inline Python heredoc crops
  with `scripts/crop_image.py` for clean prefix-matchable invocations.
- **Harness & workflow alignment** (`SKILL.md`, `references/`, `assets/template.html`,
  `README.md`): removed `$SKILL_DIR` shell expansion and ZCode-only `4_5v`/
  `visual-judge` coupling in favor of `opencode`/`agy` native vision +
  absolute-path subagent delegation; moved session `work/` to `/tmp/agy/` or
  `/tmp/opencode/` (avoids `review-gate` false triggers); aligned kid-page
  default language with source worksheets; added multi-child `HR_MEMORY`,
  `HR_ARCHIVE_DIR`, Telegram original-file upload guidance, no-color-emoji rule,
  and `<` / `>` HTML escaping notes.

## v1.6.0 — 2026-11-30

### tech-writing

- Initial release: cross-harness technical writing and de-AI review skill
  targeting Chinese-first (and English) system/architecture design docs (RFC,
  ADR), research reports, incident postmortems, and Diataxis engineering docs
  (Tutorial, How-to, Reference, Explanation, README).
- Two-pass separation: Pass 1 structures and drafts using document blueprints
  and `ruanyf/document-style-guide` / Strunk clarity rules; Pass 2 runs a
  fact-frozen de-AI tightening audit adapted from `Humanizer-zh`, `humanizer`,
  and `stop-slop`, without injecting casual or bloggy filler. Long documents
  hand Pass 2 to a fresh subagent when the harness supports it.
- Technical content preservation red line: blocks edits to code, flags, config
  keys, error strings, version numbers, and certainty qualifiers; Pass 2 removes
  or rephrases but never adds facts. Missing evidence gets `[待补充: ...]`,
  agent-proposed alternatives or risks get `[待确认]`, and every placeholder is
  listed in the delivery note.
- Quality gate: Mode A scores five dimensions (pass >= 40/50, each >= 7); Mode B
  skips Structure (pass >= 32/40). Deductions caused only by missing material
  are reported as gaps instead of being "fixed" by invention.
- `scripts/lint.py` (stdlib only): flags emoji, high-confidence AI phrases,
  CJK-Latin spacing, half-width punctuation after Chinese, malformed ellipsis,
  skipped headings (errors) plus context-dependent phrases, sentences over 40
  units, stacked transitions, and inconsistent number spacing (warnings); lists
  placeholders; supports `<!-- lint-ignore-start/end -->`.
- Style anchors use only facts present in each Before text, so the examples
  model the red line instead of contradicting it.
- Progressive-disclosure layout: concise `SKILL.md` entrypoint plus on-demand
  references (`references/doc-blueprints.md`, `references/style-zh-en.md`,
  `references/de-ai-review.md`) and Chinese `tech-writing/README.md`.

## v1.5.1 — 2026-10-01

### homework-review

Adversarial review of v1.5.0 (11 findings, PASS-WITH-FIXES) applied — packaging
fixes only; the vision-fallback core is unchanged:

- **Label honesty**: the `heif-convert` one-liner now states its actual field
  outcome (ran 2026-10-01, failed `Unsupported codec` on all files) instead of
  the inverted "field-tested command" label; "verified" now scopes to what was
  verified (decoder mechanism via locally extracted plugin — the system-wide
  apt install was not yet run). Install hints are explicitly non-blocking
  ("for next time; do not wait").
- **Ambiguity fix**: the chain is explicit now — heif-convert (optional) →
  bundled converter over its JPGs or the originals (never both) → later phases
  and vision dispatches use only the normalized `work/` set; no double
  conversion, one canonical page-image set.
- **Crop recipes fixed where it matters**: Phase 2 "third look" and
  `references/image-analysis.md` Pass 3 switch from ImageMagick `convert` to a
  Pillow snippet — `convert` rides the same system libheif and fails on
  HEVC-coded HEICs when the decoder plugin is missing, the exact field failure.
- **Portability**: harness-specific names (4_5v, error 1210, visual-judge agent
  types) demoted to "in ZCode:" examples inside a generic trigger and remedy
  (delegate to any image-capable subagent; if none, ask the user to paste
  inline or switch to a vision-capable model).
- **Dispatch hygiene**: Phase 1 now instructs to EMBED the image-analysis.md
  pass-1/pass-2 templates in every transcription dispatch (subagents cannot
  read the skill folder).
- **Wording**: glob hardened to `*.HEIC *.heic`; "built without the HEVC
  decoder" corrected to "missing the HEVC decoder plugin"; the universal "no
  vision step digests them directly" hedged to "treat any non-JPG/PNG input as
  un-viewable until proven otherwise".
- README "Key hard-won behaviors" gains item 8 (local-first ingestion + vision
  fallback); Environment requirements now name the `libheif-plugin-libde265`
  fix. Ordering of converters is unchanged (heif-convert first) per the
  skill owner's preference.

## v1.5.0 — 2026-10-01

### homework-review

- **Convert non-JPG/PNG photos locally, first** (Phase 1 rewritten): HEIC (or any
  non-JPG/PNG format) arrives as a raw binary attachment no vision step digests;
  convert to JPG locally BEFORE any analysis. First try the system converter
  one-shot (`for f in *.HEIC; do heif-convert "$f" "${f%.HEIC}.jpg"; done`,
  Ubuntu: `sudo apt install libheif-examples`), then — always, because it also
  normalizes to long edge ≤2000px / quality 85 — the bundled
  `convert_images.py`. Field-tested 2026-10-01.
- **Codec fix documented**: `heif-convert` failing with `Unsupported codec` means
  system libheif lacks the HEVC decoder; on Ubuntu the verified fix is
  `sudo apt install libheif-plugin-libde265` (needs the user's password — ask
  them to run it; the bundled Pillow converter covers the gap meanwhile).
- **Vision fallback to visual-judge agents** (field-tested 2026-10-01): local
  conversion ≠ viewable images. If Read returns only a CDN/text URL and the 4_5v
  image MCP answers `1210` on every input (including known-good public URLs —
  server-side dead), stop probing image tools and dispatch the Phase 2
  transcription passes to `documents:visual-judge` / `pdf:visual-judge` agents,
  whose Read renders JPG/PNG natively: normalized JPGs for pass 1, full-res
  crops (Pillow from the ORIGINAL files) for pass 2. Phase 5's optional visual
  check now names the same judge dispatch as the no-native-vision gate.

## v1.4.0 — 2026-09-19

### homework-review

- **Figures follow the source** (new ground rule 6): when an original problem
  carries a figure (coin/object arrays, jump number lines, area models,
  comparison bars), the booklet now redraws it — in that problem's Fix block and
  in fresh-number practice analogs of the same figure family. Quoting a pictured
  problem as text alone quietly changes the question (a 7 × 21 penny array became
  bare text in the 2026-09-18 booklet, which prompted this).
- New `references/figures.md`: hard rules (structure must match the source,
  counts Python-verified, inline SVG only, sizing), a which-figure-when table,
  and copy-adapt snippets — Python generator for object arrays (dots/trees,
  optional dashed distributive split with column braces), jump number line with
  arrow markers, labeled area model, "n times as many" comparison bars.
  Smoke-tested: all four families render clean in the PDF pipeline (147-coin
  array, 8-jump line, 4-cell model, 5-unit bars, 5×14 tree array).
- `references/image-analysis.md`: Pass 1 now transcribes figures (type,
  dimensions, labels, partitions); interrogation questions demand COUNTING
  figures; crops cover figure regions; Phase 2 output gains a figure inventory.
- `references/content-design.md`: Fix blocks redraw their source figure under
  the qbox; practice items in figure families ship with fresh figures;
  find-the-mistake variants may plant the error in the figure.
- `SKILL.md` (ground rule, Pass 1, Phase 4 bullet, files table),
  `assets/template.html` (pointer comment), `README.md` (tree + behaviors)
  updated to point at the library.

## v1.3.0 — 2026-09-12

### homework-review

- **Knowledge points grouped by subject** in the learning-profile memory
  (`~/.homework-review/memory.md`): `## Mastery Overview` now holds one
  `### <Subject>` sub-table per subject (`### Math 数学`, `### Language Arts
  英语语法`, …; slugs match the Session Log's `· <subject> ·` field), and each
  sub-table drops the redundant Subject column. Existing profile migrated
  in place (16 math + 2 language-arts rows).
- `references/memory-protocol.md`: format template and write rules updated —
  new rows go under the matching subject sub-table, a new subject creates its
  sub-table, points never move between subjects. SKILL.md Phase 6 points to
  the grouping rule.

## v1.2.0 — 2026-09-05

### homework-review (renamed from homework-error-review)

- **Global rename** `homework-error-review` → `homework-review`: skill directory,
  SKILL.md `name` field, all docs/scripts references, and the distribution zip.
- **Memory file moved**: `~/.homework-error-review/memory.md` →
  `~/.homework-review/memory.md` (existing profile migrated); environment override
  renamed `HER_MEMORY` → `HR_MEMORY`.
- Selftest re-run 7/7 from the renamed tree; installed copy re-synced under the
  new name (old `~/.agents/skills/homework-error-review/` removed).

## v1.1.1 — 2026-09-05

### homework-review

- **Archive rule** (Phase 6): every delivered PDF + HTML source is archived into
  `~/homework-review/YYYY-MM-DD-<subject>/` — together with the memory file this
  forms the child's complete learning record. Existing booklets retroactively
  archived (2026-09-01-math … 2026-09-05-math).

## v1.1.0 — 2026-09-05

### homework-review

- **Subject confirmation gate** (Phase 0): declare subject/textbook/grade with
  evidence from one page before full analysis; halt on mismatch with the user's
  description. Prevents whole-run misidentification (a grammar worksheet was once
  fully misread as multiplication homework before this rule).
- **Practice dedup**: session log now records each generated item's key parameters
  ("Practice items used"). Phase 5 checks past parameters before finalizing —
  same skills, always fresh numbers/sentences. Read-only check; never adds topics
  (the sole permitted generation-time memory use).
- **Score backfill loop**: delivery message now always invites the parent to
  report missed items; protocol defines the backfill procedure (update Practice
  line, adjust mastery status, offer — not auto-generate — variant practice).
- **tests/selftest.py**: one-command install verification (deps, fonts, renderer,
  full template build + QA gate) for any platform.

## v1.0.0 — 2026-09-05

### homework-review

- Initial release: 6-phase workflow (image ingestion → anti-hallucination error
  identification → knowledge extraction → booklet generation → PDF QA → delivery),
  persistent learning-profile memory (records only, never intervenes),
  cross-platform support (Windows/macOS/Ubuntu; Python core; Node+playwright or
  system Chromium/Edge; base64 @font-face font embedding), HTML/CSS template,
  setup/convert/render/QA scripts, Noto Sans SC fonts (OL 1.1) bundled for
  offline use.
