---
name: homework-review
description: >-
  Analyze graded homework/test photos (with teacher markings) to find wrong answers,
  extract knowledge points, and generate a kid-friendly explanation + practice workbook
  PDF with a separate answer key page. Use when the user provides photos of a child's
  graded homework, quiz, or test and asks for 错题分析, 错题讲解, homework error analysis,
  wrong-answer review, knowledge point extraction, similar practice problems, or a
  review/practice PDF generated from graded work. Works for any subject (math,
  language arts, science); kid-facing pages mirror the source worksheet language by
  default, plus a Chinese parent summary page.
---

# Homework Review — graded work → explanation + practice PDF

You are given photos of a child's graded homework or test. Your job: identify every
wrong answer, extract the knowledge points being tested, and produce ONE polished PDF:
explanations and worked examples covering **all** wrong questions (plus variants and
deeper-check questions), similar practice problems, a Chinese parent summary page, and
an answer key as the **separate last page**.

The HTML→PDF template and scripts are bundled in this skill — no external plugin needed.

## Ground rules (read first)

1. **Never trust vision or prose arithmetic.** Every claimed answer (student's wrong
   value AND the correct value) AND every booklet number (unit score, lost-point
   subtotals per error pattern, stat-card counts vs. table/Fix counts, practice point
   totals and rubric tiers) must be computed or verified in Python before it enters
   the PDF. This applies to math, and to any checkable fact.
2. **Vision models auto-correct wrong answers.** A first-pass transcription will often
   "read" what the student *should* have written instead of what they wrote. A second,
   anti-hallucination pass is MANDATORY. Read `references/image-analysis.md` before
   Phase 2 — it contains the prompt templates that find the real errors.
3. **Answers on the last page, always.** Parents print these. The answer key must be
   its own final page, never sharing a page with questions.
4. **Tone & Grade 3–4 readability:** written TO the child ("you"), encouraging,
   celebrate what went right before fixing what went wrong. Write so a Grade 3–4 child
   (age 8–10) understands every explanation at first glance: short sentences (8–14
   words), one idea per bullet or step, plain concrete wording, and NO adult jargon or
   stacked metaphors. The parent summary page (Chinese) sits just before the answer
   key. Keep generated HTML/PDFs free of color emoji (use plain-text symbols `★`, `✔`,
   `✗` and CSS badges).
5. **Original question order:** Order both the `How You Did` error overview table and
   all `Fix` explanations strictly in the source worksheet/test's original question
   order (e.g., Q1 → Q4 → Q8 → … → Q30) so the child can follow along with their test
   paper without flipping back and forth.
6. **Page numbers on every page:** Every page in the PDF (cover, explanations,
   checklist, practice, parent page, answer key) MUST have a visible page number
   (`N / Total`) centered at the bottom via `<div class="pg-num">N / Total</div>`.
7. **Memory records, never intervenes.** Every session reads and updates the
   learning-profile memory file (`references/memory-protocol.md` has the format),
   but the memory must NEVER change booklet content on its own: do not add review
   items, trend notes, or any historical material unless the user explicitly asks
   for review/history.
8. **Figures follow the source.** When an original problem carries a figure (coin
   array, jump number line, area model, comparison bars), the booklet redraws it:
   in the Fix for that problem AND in its practice analogs (fresh numbers, fresh
   figure of the same family). Quoting a pictured problem as text alone quietly
   changes the question. Drawing rules + copy-adapt SVG snippets:
   `references/figures.md`; drawn counts are verified like arithmetic (rule 1).

## Workflow

### Phase 0 — Intake

**Read the memory file first** (default `~/.homework-review/memory.md`, or
`$HR_MEMORY`; for multi-child households use `~/.homework-review/<child>/memory.md`,
see `references/memory-protocol.md`): know what the child has studied and missed
before — background only, it must not alter booklet content.

**Subject confirmation gate (mandatory first).** Before analyzing anything in
bulk, look at ONE representative page and declare: subject (math / language arts /
science / …), textbook or worksheet family, grade level, and the evidence you see
(printed headers, question style, e.g. "Wonders grammar page — sentence-combining
exercise"). If this contradicts what the user said or what you assumed, STOP and
confirm with the user before running the full analysis — a wrong subject assumption
silently corrupts every later phase (a grammar worksheet was once fully
misread as multiplication homework).

Confirm from the user's message and the images: subject, grade level, source
(textbook/worksheet name if visible), visible score. Note the worksheet language:
keep original question text verbatim (translated paraphrase only as an aid if the
user asks). Default output: kid-facing workbook and answer key mirror the source
worksheet's language (English for English worksheets, Chinese for Chinese ones) +
one Chinese parent summary page (unless requested otherwise).

### Phase 1 — Image ingestion

**Session working directory (keep workspace and archive clean):** put `work/`,
crops, `graded.json`, build scripts, preview PNGs, and intermediate HTML/PDF files
ONLY in a temp directory outside the workspace and archive —
`/tmp/agy/homework-review/<session>/` in Antigravity (`agy`),
`/tmp/opencode/homework-review/<session>/` in OpenCode, or a scratch temp folder
elsewhere. NEVER create `work*/`, `booklet-src/`, or `*-previews/` inside the active
workspace or inside `$HR_ARCHIVE_DIR` (if a workspace-scoped visual subagent needs
temporary preview PNGs, delete that temporary preview folder immediately after the
check). Writing scratch files into a git workspace pollutes the repo and can trigger
OpenCode's `review-gate` plugin.

iPhone photos usually arrive as HEIC. Treat ANY non-JPG/PNG input as un-viewable
until proven otherwise and convert to JPG locally FIRST, before any analysis. If
photos arrive via chat compressed (e.g., Telegram album compression to ~1280px), ask
the user to resend original files ("send as file") before trusting Pass 3 on tiny
digits or dense arrays.

Run the bundled cross-platform converter (Windows: `python`, macOS/Linux: `python3`;
substitute `<skill-dir>` with the literal directory path of this `SKILL.md` — avoid
shell `$VAR` expansion). It decodes HEIC via `pillow-heif`, applies EXIF orientation,
disambiguates duplicate filenames, and writes normalized JPGs (long edge ≤2000px,
quality 85) into `<work-dir>/`:

```bash
python3 <skill-dir>/scripts/convert_images.py -o <work-dir> <source-images...>
```

Only if `pillow-heif` is missing and `convert_images.py` fails on HEIC on a desktop
host with `libheif` installed, you may try `heif-convert` as a fallback and then feed
those JPGs (never both) into `convert_images.py`. Every later phase and vision pass
uses ONLY the normalized JPGs in `<work-dir>/`.

**Vision and subagent path (`opencode` / `agy`):** both OpenCode (`glm-5.4` /
`glm-5.3-flash` via `read`) and Antigravity (`read_file`) view JPG/PNG natively. If
the active model cannot view images or you want an isolated fresh-eyes Pass 2 / visual
QA check, run all conversion and Pass 3 crop scripts in the **main agent** first, then
delegate read-only inspection to an image-capable subagent (`general` in OpenCode via
`task`, or `research` / `self` in `agy`) passing **absolute image paths** and
EMBEDDING the pass-1/pass-2 prompt templates from `references/image-analysis.md`
(subagents may not be able to read this skill folder or run scripts).

### Phase 2 — Error identification (THE critical phase)

Work page by page. Two passes minimum:

**Pass 1 (inventory).** For each page, transcribe: exercise directions, every question
number and text, the student's handwritten answer/work, and every teacher mark
(✓ / ✗ / circle / correction / deducted points). Record which items show error marks.
Also inventory every printed FIGURE (type, exact dimensions like rows × columns,
labels, partition lines) — figures are transcribed like text and redrawn in the
booklet (`references/figures.md`).

**Pass 2 (anti-hallucination re-read) — mandatory for every item with an error mark
and every item you're not 100% sure of.** Re-read character-by-character using the
template in `references/image-analysis.md` so vision models do not auto-correct the
student's wrong work.

**Third look if still uncertain:** crop the suspect region from the ORIGINAL image at
full resolution using `<skill-dir>/scripts/crop_image.py` (see `references/image-analysis.md`),
and analyze the crop. Cross-check against any error-analysis sheet the student filled in (e.g., a
"Test Analysis" page with circled question numbers) and against the visible score
(e.g., 22.5/28 implies 5.5 points lost — your error list must explain the deduction).

**Verification gate.** Before leaving Phase 2, verify in Python: (a) the correct
answer of every problem, (b) the arithmetic relationship between the student's wrong
answer and the right one (off-by-ten? dropped digit? missing carry?). Produce:

- Error table: `problem | student wrote | correct | error pattern (one short phrase)`
- "What went right" list (used for encouragement on page 2 of the PDF)

### Phase 3 — Knowledge points & content design

Read `references/content-design.md` for full rules. In brief:

1. **Group errors into patterns.** Usually 2–4 errors share one root cause ("all in
   the final adding step", "confused so/because direction"). Name the pattern — it
   becomes the spine of the booklet.
2. **Pick ONE central metaphor** for the key concept (road signs for conjunctions;
   KEEP/LOOK/CHANGE for rounding; the newborn hundred for carrying). Kid booklets
   live or die on this.
3. **Plan the document** (structure is fixed, see template):
   - `1. How You Did` — praise + stats cards + error overview table
   - `2. The Big Idea` — the metaphor + a concept table
   - `3+. Fixes` — one block per wrong question: `You wrote` / `Good job + What to fix` / `How to get full points` + `A great answer: ... ✔`
   - `4/5. Checklist / habits` — a 3-step routine + "danger signs" table
   - `5/6. Your Turn` — practice in Parts A/B/C/D
   - `Parent summary (Chinese)` — error patterns + tutoring advice
   - `Answer Key` — last page
4. **Practice coverage rules:** every original error gets (a) its Fix and (b) ≥1
   directly analogous practice item; add variant items (same skill, new surface) and
   1–2 ★ challenge items (find-the-mistake format works brilliantly — reuse the
   child's own error as the planted mistake). Verify every practice answer in Python
   BEFORE writing the answer key. **Hard rule: practice targets ONLY this session's
   errors — never add items from past weak points unless the user explicitly asks
   for review/history.**
5. **Dedup against past practice (the one permitted memory read at generation
   time).** Before finalizing the practice set, scan the session log's "Practice
   items used" lines in the memory file: you may test the SAME skills again, but
   with fresh numbers/sentences — never reuse a parameter set the child has
   already seen (e.g. if 6 × 37 and 9 × 45 appeared before, pick 6 × 39 and
   9 × 54 now). This check only swaps parameters; it never adds or removes topics.

### Phase 4 — Build the HTML

Copy `assets/template.html` into `<work-dir>/booklet.html` and fill sections in
place. Follow `references/layout-rules.md` for pagination, typography traps, and QA:

- Keep each `<div class="page">` within 40–100% fill and end every `.cover` / `.page`
  with `<div class="pg-num">N / Total</div>`.
- Give sentence/explanation practice items >= 3–4 full-width `.wline` rows (extend
  rows to fill ~75–92% of sparse practice pages).
- Avoid line-start em-dashes, HTML-escape `<` / `>`, and preserve `page-break-inside:
  avoid` on `.q`, `.fix`, `.tip`, `.stats`, and `tr`.
- Redraw every source figure as inline SVG (`references/figures.md`; fresh numbers
  for practice analogs, counts verified in Python).
- **Pre-render content & consistency gate (mandatory before Phase 5):** run through
  the audit checklist in `references/content-design.md` — (a) dogfood every rule you
  teach (every model answer in Fixes and Answer Key must pass the booklet's own test,
  e.g. quotation marks or `so`/`because`, and never re-use a detail an earlier item
  crossed out), (b) no answer spoilers (neutral follow-up labels on MC items, never
  bold the target word in practice) and clean peer names in Part D (never use the
  real child's name; N stated students = N distinct names), (c) verify all counts and
  parent-page cross-references (pattern deductions sum to total lost points; stat
  cards match table/Fix counts; parent-page question numbers and open-ended grading
  notes match the finalized practice set).

### Phase 5 — Render & QA loop

One command does HTML-lint→fonts→render→PDF-QA (Windows: `python`, macOS/Linux:
`python3`; substitute `<skill-dir>` with the literal path to this skill):

```bash
python3 <skill-dir>/scripts/make_pdf.py <work-dir>/booklet.html --output <work-dir>/booklet.pdf
```

`make_pdf.py` runs static HTML pre-flight checks (`scripts/check_html.py`: dead CSS
tag.class selectors, `.pg-num` sequence, duplicate `Part A–D` headings, MC label
spoilers, Answer Key `Pts` sum vs. rubric, color emoji), embeds local Noto Sans SC
fonts in a temp copy, renders via Playwright (or Chromium fallback), and runs the PDF
QA gate (`scripts/check_pdf.py`: footer-excluded page fill, exact page count match,
CJK font embedding, printability). Fix any HTML, blank (`<5%`), or low-fill (`<40%`)
failure and re-run. All three gates (`check_html`, span-level CJK font check, and
`PRINT: printable PDF OK`) MUST pass before delivery.

First use on a machine: `python3 <skill-dir>/scripts/setup_env.py`.

**Visual cross-check (default when >= 4 pages or any redrawn SVG):** render page
PNGs with `python3 <skill-dir>/scripts/check_pdf.py <work-dir>/booklet.pdf --pngs <work-dir>/previews`.
When isolated image-capable subagents are available (`opencode`: `task`, `agy`:
`invoke_subagent`), pass **ONLY absolute PNG paths** and a short checklist (layout
collisions, blank table/writing-cell usability and visible borders, answer spoilers,
part-heading sequence, page numbers `N / Total`, clipped SVGs, writing-line spacing)
with no drafting rationale for a fresh-eyes visual pass/fail; otherwise inspect the
PNGs directly with `read` / `read_file`. For shorter booklets without SVG figures,
this visual check is optional.

### Phase 6 — Deliver, archive & remember

**Archive the deliverables (single source of truth — never dual-copy):** after the
QA gate passes, ALWAYS run the bundled archiver so deliverables land in the exact
canonical structure `<archive-root>/<subject>/<YYYY-MM-DD>/` (default archive root:
`~/homework-review`, override: `$HR_ARCHIVE_DIR`; multi-child: pass `--child <name>`)
and `<archive-root>/INDEX.md` stays up to date:

```bash
python3 <skill-dir>/scripts/archive_deliverable.py --subject <subject> --date YYYY-MM-DD <work-dir>/booklet.pdf <work-dir>/booklet.html
```

Include any optional report/transcript `.md` file in the same command. The archiver
rejects non-deliverable scratch files (`.py`, `.jpg`, `.heic`, `.json`, `work*/`,
`previews/`), keeping the archive clean. **Never maintain duplicate editable copies**
in both the active workspace and the archive directory (subsequent edits silently
diverge). If the user wants deliverables visible in the active workspace, either set
`HR_ARCHIVE_DIR` to the workspace or create symlinks pointing to the archive files —
never copy. When auditing or fixing an existing booklet later, always edit and
re-render the canonical file in the archive folder, then run `archive_deliverable.py --reindex`.
Report the archive path to the user as the primary PDF location (if delivering via
Telegram, `tg-send` / `/tg` can also forward the PDF directly).

**Update the memory file BEFORE reporting to the user** (protocol:
`references/memory-protocol.md`, default `~/.homework-review/memory.md` or
`$HR_MEMORY`): append the session log entry — including the "Practice items used"
line with each item's key parameters (needed for future dedup) — update the Mastery
Overview rows for this session's knowledge points (GROUPED BY SUBJECT, one
`### <Subject>` sub-table per subject under `## Mastery Overview`), and update the
`Last updated: YYYY-MM-DD.` date in the file header.
Memory records only — it must not have influenced the booklet (dedup parameter
swaps are the sole exception, per Phase 3 rule 5).

Give the user: the PDF path, the editable HTML path, the confirmed error table
(the one from Phase 2), and a one-paragraph pattern summary. **Always end the
delivery message with the backfill invitation** (adapt wording, keep the ask):

> 做完后告诉我错了几题/哪几题（例如"错了第 3、7 题"），我会更新学习档案，
> 下次的练习会自动避开出过的题目、换新的数字。

When the user later reports results: backfill that session's Practice line
(e.g. "10 items, 8 correct, missed #3 #7"), adjust Status per the protocol, and
offer the targeted variant worksheet for whatever was missed.

## Files in this skill

| Path | Purpose |
|---|---|
| `references/image-analysis.md` | Vision transcription protocol + anti-hallucination prompt templates. Read before Phase 2. |
| `references/figures.md` | Figure library: redraw source figures (arrays, jump number lines, area models, comparison bars) as inline SVG, with a Python array generator. Read with Phase 3/4 whenever any source problem has a picture. |
| `references/content-design.md` | Error grouping, metaphor, Fix block anatomy, practice design, tone, verification. Read before Phase 3. |
| `references/memory-protocol.md` | Learning-profile memory file: location, format, read/write rules, review-mode trigger. Read at Phase 0 and Phase 6. |
| `references/layout-rules.md` | Pagination, fill, punctuation, QA loop details. Read when building/fixing HTML. |
| `assets/template.html` | The complete HTML/CSS template with section skeleton and subject add-ons. Copy it in Phase 4. |
| `scripts/setup_env.py` | First-use setup: downloads fonts to `assets/fonts/`, checks Python deps + browser, per-OS hints. Cross-platform. |
| `scripts/convert_images.py` | HEIC/JPG/PNG → normalized JPG via Pillow+pillow-heif (EXIF-aware, collision-safe). |
| `scripts/crop_image.py` | Full-resolution normalized-box cropper for Pass 3 inspection (EXIF-aware, HEIC-capable). |
| `scripts/make_pdf.py` | One-command build: HTML lint → embed fonts (temp copy) → render (Node/playwright, fallback browser) → PDF QA. |
| `scripts/check_html.py` | Static HTML pre-flight QA: CSS tag.class mismatches, `.pg-num` sequence, duplicate `Part` headings, MC spoilers, Answer Key `Pts` sum, color emoji. |
| `scripts/render_pdf.js` | Playwright renderer (resolves global/nested `@playwright/mcp` + `/opt/playwright` or system browsers). |
| `scripts/render_browser.py` | Headless-browser fallback renderer (Chrome/Edge/Chromium or `/opt/playwright`, `/opt/puppeteer` shell). |
| `scripts/check_pdf.py` | PDF QA (`pymupdf` or `pypdf`+`pdftoppm` fallback): footer-excluded fill gate, page count check, text sanity, span-level CJK font gate, printability gate. |
| `scripts/archive_deliverable.py` | Archives clean deliverables (`.pdf`/`.html`/`.md`) into `<archive-root>/<subject>/<YYYY-MM-DD>/`, rejects scratch files, and regenerates `INDEX.md`. |

## Environment requirements (Windows / macOS / Ubuntu / Paseo Docker)

- Python 3.9+ with `pillow` (`pillow-heif` for HEIC; `pymupdf` or `pypdf`+`pdftoppm` for full PDF QA).
  In PEP 668 containers with `uv`: `uv pip install --system --break-system-packages pillow-heif pymupdf`.
- Optional host fallback for HEIC: `heif-convert` (`libheif-examples` + `libheif-plugin-libde265`).
- ONE renderer, auto-detected in this order:
  1. Node.js + playwright (including `@playwright/mcp`'s bundled `playwright`)
  2. Any Chromium browser or headless shell — Chrome, Edge, Chromium, or `$PLAYWRIGHT_BROWSERS_PATH` / `$PUPPETEER_CACHE_DIR`
- Fonts: bundled in `assets/fonts/` (or downloaded once by `setup_env.py`) and embedded into each PDF at build time (base64).
- Run scripts with `python3` (macOS/Linux) or `python` / `py` (Windows).
