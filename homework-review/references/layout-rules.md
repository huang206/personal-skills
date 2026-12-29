# Layout Rules — pagination, fill, and the QA loop

The template (`assets/template.html`) already encodes most rules in CSS. This file
explains the ones that require judgment while filling it, and the render→check→fix
loop that produced clean output on every field-tested booklet.

## Page model

- `@page { size: A4; margin: 0 }` — real margins come from `.page` padding
  (13mm 16mm 18mm, leaving room at the bottom for the page number). The cover is its
  own fixed-height flex box (296mm — 1mm short of the sheet, so it never spills a
  blank page), and `.page` uses `position: relative; min-height: 295mm;`.
- **Page numbers on every page (mandatory):** Every `.cover` and `.page` must end
  with `<div class="pg-num">N / Total</div>` (centered at `bottom: 7mm`) so every
  printed page — cover, explanations, practice, parent page, and answer key — is
  numbered.
- One `<div class="page">` ≈ one printed page. `page-break-after: always` on every
  `.page` except the last (CSS handles the last one automatically).
- You choose what goes in each `.page`. Chrome will overflow extra content to a new
  page — that creates a near-empty "spill page" (fill < 15%), which the QA gate
  catches. Fix by moving/splitting `.page` boundaries.

## Chunking guidance (field-tested)

| Section | Per-page quantity |
|---|---|
| How You Did (praise + 3 stat cards + error table + note) | exactly one page |
| Big Idea (metaphor + concept table + tip) | one page |
| Fix blocks | 2 long or 3 short per page |
| Checklist/habits page (table + danger signs + warm-up) | one page |
| Practice items | 5–8 per page depending on length |
| Answer key | one page (12 rows fits; if longer, let the table split by rows) |
| Parent page (Chinese) | one page |

Fill target per page: 40–100%. Pages below 40% read as abandoned — add genuinely
useful content (a warm-up strip, a cheat-sheet table, a hint line), don't pad with
decoration.

## Typography traps (each one caused a real defect once)

1. **Em-dash at line start.** Justified text can wrap `— ` to a line start. Mid-sentence,
   prefer `:` or `,` rewrites: "trust the paper — then fix it" → "trust the paper, and
   then fix it". In table cells, put the dash-explanation on a new line via `<br>`
   deliberately. (Note: `check_pdf.py` does not flag line-start dashes automatically; check
   visually or in HTML.)
2. **Fixed heights / absolute positioning.** The cover uses flex + `margin-top:auto`
   for its footer. Never use `position:absolute` for body content in print layout —
   the only sanctioned `position:absolute` element is `.pg-num` anchored at
   `bottom: 7mm` inside each `.cover` / `.page`.
3. **Options on one line** joined with `&nbsp;&nbsp;&nbsp;`; 4 options of similar
   width can use `.opts.two-col` (CSS multi-column).
4. **Answer blanks & sentence writing lines**: Use `<span class="blank"></span>`
   only for short fill-ins (a number or 1–3 words). Whenever a practice question
   asks the child to **write a sentence, rewrite an answer, or explain**, ALWAYS use
   `<div class="write-lines">` with **at least 3–4 full-width `.wline` rows**
   (`height: 9.5mm` each, `Answer:` label once above — never 1 cramped line). Grade
   3–4 children write big and need generous vertical and horizontal writing space.
   If a practice page still has empty vertical space below the last question,
   increase the `.wline` count on that page's questions to comfortably fill ~75–92%
   of the page (leaving clean clearance above `.pg-num`).
5. **Fonts**: the CSS stack is `"NotoSansSC-Local", "Noto Sans SC", "Microsoft YaHei",
   "PingFang SC", "DejaVu Sans", sans-serif`. `NotoSansSC-Local` comes from base64
   @font-face rules that `make_pdf.py` injects at build time from the bundled TTFs
   (assets/fonts/). Do NOT add `<link>`/`url()` references to font files in the
   HTML — relative-path @font-face from a `file://` page is CORS-blocked by
   Chromium (silently falls back to system fonts); base64 injection is the only
   reliable local-font path. Weight 900 (hero, h1, stat numbers) needs the Black
   face — `setup_env.py` downloads all three weights.
6. **No external resources.** No `src=`, no `@import`, no web fonts, no remote
   URLs. All CSS inline; diagrams must be inline SVG. (Exception: the base64
   @font-face block injected by `make_pdf.py` — local, embedded, offline.)
7. **HTML-escape `<` and `>`.** In comparison/inequality problems (e.g. `a < b`),
   always write `&lt;` and `&gt;` in HTML prose; an unescaped `<` followed by a letter
   is parsed as an HTML tag and silently dropped.
8. **Two-column note-taking tables (`.grab`):** Use the template's built-in
   `table.grab` (`<td class="left grablab">` + `<td class="grabblank">`). Never
   invent ad-hoc selectors like `table.grablab td` (which silently fail to match
   `<td class="grablab">` and collapse the writing column to an unusable sliver).

## Render & QA loop

One command (Windows: `python` / `py`; macOS/Linux: `python3`; substitute `<skill-dir>`
with the literal path to this skill, no shell `$VAR` expansion):

```bash
python3 <skill-dir>/scripts/make_pdf.py booklet.html --output booklet.pdf
```

`make_pdf.py` runs `check_html.py` (pre-flight HTML/CSS/content lint), embeds fonts
into a temp render copy (never leaving `.render.html` behind on failure unless
`--keep-render-html` is passed), renders via Node+playwright (falling back to
Chrome/Edge/Chromium/headless-shell), then runs `check_pdf.py` (`pymupdf` primary, or
`pypdf` + `pdftoppm` fallback). Note: `check_pdf.py` excludes the bottom 5% `.pg-num`
footer strip when measuring page fill so page numbers cannot mask blank or spill pages.

Interpret `check_html.py` and `check_pdf.py`:

| Output | Meaning | Fix |
|---|---|---|
| `CSS_SELECTOR_MISMATCH` | a `tag.cls` CSS rule targets a tag that never carries `cls` (e.g. `table.grablab` when `grablab` is on `<td>`) | fix the selector (`table.grab td.grablab`) so writing cells render with proper width and borders |
| `PG_NUM_FAIL` | missing or misnumbered `<div class="pg-num">N / Total</div>` | add/renumber `.pg-num` on every `.cover` and `.page` |
| `DUPLICATE_PART_HEADING` | same `Part X` appears twice without `(continued)` | renumber parts uniquely or append `(continued)` |
| `MC_SPOILER` | follow-up labels list N-1 of N choices, giving away the omitted right option | switch to neutral labels (`Wrong #1 (letter ___):`) |
| `POINTS_MISMATCH` | Answer Key `Pts` sum disagrees with practice header or rubric top tier | recompute in Python and align all three |
| `EMOJI_FAIL` | color emoji present in HTML body | replace with plain-text symbols (`★`, `✔`, `✗`) |
| `PAGE_COUNT_FAIL` | rendered PDF page count differs from HTML `.cover`/`.page` count | content overflowed onto a spill page; rebalance `.page` boundaries |
| `FILL FAIL` / `page N: fill NN%` < 40 | spill page or overstuffed section | move `.page` boundary; merge or split sections (`--allow-low-fill` only for placeholder templates) |
| `BLANK FAIL` (< 5%) | trailing empty `.page` or stray break | check last `.page` has content; remove stray breaks |
| `FONT FAIL: simple-font CJK` | CJK text span carried by non-composite / non-embedded font | run `setup_env.py` (downloads fonts), rebuild via `make_pdf.py`; never ship a PDF failing this |
| `PRINT FAIL` | printer/RIP hazard (PostScript `pdftops` error, unembedded font, mixed page sizes, corrupt image stream, MuPDF syntax warning, or print-locked PDF) | fix the reported font/image/page-size issue and re-render; never ship a PDF failing `PRINT FAIL` |
| text extraction empty | raster-only PDF (screenshot pipeline used by mistake) | re-render via the bundled scripts |

Iterate render→check until: expected page count, every page 40–100% fill, font check
pass, no blank pages. Two iterations is typical; four is the historical max.

## Optional visual gate

If the harness has vision, render previews and inspect:

```bash
python3 <skill-dir>/scripts/check_pdf.py booklet.pdf --pngs previews
```

Check page 1 (cover: hero/kicker/footer placement), one Fix page (vertical math
layout alignment), the practice page (numbering 1..N complete, blanks visible),
and the answer key (all rows present). Look specifically for: overlapping text,
tables past margins, misaligned column arithmetic, orphan headings at page bottom.

## Known-good reference values

From field-tested booklets (A4, this template): cover fills ~96%; content pages
land 45–98%; a 5-Fix booklet with 10–12 practice items totals 7–8 pages + cover.
If your booklet is wildly off (e.g., 14 pages for 4 errors), you over-wrote —
cut, don't shrink fonts.
