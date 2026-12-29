# Content Design — from error table to a booklet children will actually read

The PDF is for the CHILD first (they read it alone or with a parent), with one
Chinese page for the parent. Every design decision below follows from that.

## Tone rules (non-negotiable)

- Second person throughout: "You scored…", "You picked…", "Your turn".
- **Open with what went right** and be specific: "your multiplication facts were
  100% correct", "your commas and capital letters were strong". Earned praise only —
  name real strengths from the "what went right" list.
- Never harsh. Errors are traps, sneaky questions, or slipped steps — not failures.
  Good phrases: "Sneaky!", "That makes sense — but it's a trap!", "The 3 tens
  vanished", "the newborn hundred".
- **Grade 3–4 plain-language readability (mandatory):** Write so an 8–10 year old
  understands every explanation at first glance. Keep sentences short (8–14 words),
  put one idea per bullet or step, and use concrete everyday words ("Tell what you
  see", "Copy the exact word", "Give a fact from the text"). Never use adult/literary
  jargon ("real function sentence", "umbrella concept") or stack multiple metaphors
  (e.g., mixing restaurant/menu + kitchen/ingredients + umbrella). Say rules out loud
  as short chants: "Keep… Look… Change!", "the open mouth eats the bigger number".
- Close every section with forward motion: "Fix these five, and the next test is
  yours!" / "You've got this!"
- **No color emoji:** Keep generated HTML/PDFs free of color emoji; use plain-text
  symbols (`★`, `✔`, `✗`) and CSS badges instead (preserves text metrics and matches
  global agent rules).

## Error grouping → booklet spine

Group the error table into 1–3 patterns. Typical patterns:

| Pattern type | Example | Becomes |
|---|---|---|
| Process-step failure | 4 errors, all in the final adding step | "The Last Step Is Adding" (whole booklet spine) |
| Concept confusion | so/because direction reversed | "Which way does the arrow point?" |
| Rule misapplication | rounds by leading digit, not by the boss digit | "Zones, not guesses" |
| Careless variant | right method, wrong carry | "The Slow-Down Checklist" |

If errors don't group (rare), keep Fixes individual and make the Big Idea about the
meta-skill (checking work). Never force a fake pattern.

## The central metaphor

One image carries the concept. Field-tested winners:
- Conjunctions → **road signs** (and=PLUS, but=SURPRISE, or=CHOICE, so=RESULT→, because=REASON←)
- Rounding to a place → **KEEP / LOOK / CHANGE** three-step chant + the boss digit
- Which numbers round to X → **zones** (every friendly number owns a zone: 5,500–6,499)
- Carrying in addition/multiplication → **the newborn hundred / let the 9s roll over**
- Comparing numbers → **digit-by-digit until the first difference decides**

The metaphor appears in section 2, is reused in every Fix, and returns in the
checklist page. One metaphor per booklet.

## Fix block anatomy (one per wrong question, strictly in test order)

```
h2:  Question N · <span class="say">short plain-English takeaway</span>
.qbox: the original problem, verbatim
You wrote: the child's verbatim answer
Good job + What to fix: 1–2 short, concrete lines (praise first, then the exact fix)
How to get full points / A great answer: 1–3 short steps + model answer ending "✔"
```

Rules:
- **Strict original question order (mandatory):** Order both the `How You Did` error
  overview table and all Fix blocks strictly in ascending question order from the
  source worksheet/test (e.g., Q1 → Q4 → Q8 → Q11 → … → Q30). Never scramble
  questions by skill group — a child reading alongside their test paper should flip
  forward page by page, never back and forth.
- 2–3 Fix blocks per page (each block is atomic; never split one across pages).
- Keep explanations plain and direct; reuse the single central metaphor only where it
  genuinely clarifies (never force clever wording that slows a 3rd/4th grader down).
- For arithmetic: show the vertical/step layout (`.steps`, `.coladd` classes) rather
  than describing it in prose. For grammar: show the corrected sentence in bold.
- **If the original problem carried a figure, redraw it** right under the `.qbox`
  (`references/figures.md`): same rows/columns, partitions, labels and endpoints
  as the worksheet, simplified drawing style allowed. The figure is part of
  "verbatim" — quoting an array problem as text alone changes the problem. The
  [How to do it] steps may then point at parts of the figure ("the dashed line
  splits 21 into 20 + 1").

## Practice design (Parts A–D)

Structure and sizing (10–12 items total is the sweet spot):

- **Part A — direct analogs** of the errors (same skill, same format, fresh numbers).
  At least one per original error.
- **Part B — the method in its standard form** (e.g. stacked multiplication so the
  carry is visible; add-commas lines; zone-finding fill-ins).
- **Part C — word problems** mirroring the source worksheet's word problems.
- **Part D — ★ challenge, "be the teacher"**: find-the-mistake items where the
  planted mistake IS the child's own error pattern ("Maya solved 5 × 47 … 200 + 35
  = 255. Find her mistake."). This is the highest-value item type — diagnosing
  one's own error pattern proves mastery. 1–2 items.

Additional rules:
- Every answer gets a one-line "why" in the answer key (the why is where learning
  sticks — write it as a chant or pattern name when possible).
- Hints (small gray text) allowed on 2–3 items, never on Part D.
- **Figure families propagate.** When the source error's problem had a figure
  (array, jump number line, area model, comparison bars), its direct analog in
  practice ships with a FRESH figure of the same family built from the new
  numbers — counts verified in Python (`references/figures.md`). A ★
  find-the-mistake variant may plant the child's error in the figure itself
  (one jump missing, wrong cell value, bar with one unit too few).
- **Verify every answer in Python before writing the key.** For distractor-based MC,
  verify that each distractor is actually wrong AND understand what wrong belief it
  catches (state it in the key when useful).
- **Zero spoilers in practice items:** Never reveal a multiple-choice or
  circle-the-word answer through follow-up prompts (e.g., if a question asks "Which
  choice is right? Why are the other three wrong?", label the lines neutrally as
  `Wrong #1 (letter ___):` — NEVER pre-label `Ⓐ`, `Ⓒ`, `Ⓓ`), never bold the target
  word in a practice sentence, and never hint the exact distribution in a sorting
  table if avoidable.
- **Clean peer personas & non-redundant tasks in Part D:** Never use the real
  student's name (from the photo or memory file) as a fictional "other student" in
  Part D. If an intro says "Three students made your old mistakes", use three
  distinct names. Every sub-task that has writing lines (e.g., "Then write the fixed
  trailer") must earn explicit points in the Answer Key and must not silently
  duplicate the preceding item.
- **Unique Part headings:** Each practice part (`Part A`, `Part B`, `Part C`,
  `Part D`) appears once as a section start; multi-page parts use `Part X
  (continued)` instead of minting a second title or reusing an earlier letter.

## Pre-delivery content audit (mandatory before rendering)

Before running `make_pdf.py`, verify these five consistency invariants (each one
catches a recurring real-world booklet defect):

1. **Meta-arithmetic matches everywhere:** Verify in Python that (a) error-pattern
   deductions on the Chinese parent page sum to the exact total lost points
   (`max_score - score`), (b) stat cards and prose counts ("Three of your four
   fixes...") match the actual rows in `How You Did` and the actual Fix count, and
   (c) Answer Key `Pts` column sums exactly to the practice header and the top
   tier of `How did it go?`.
2. **Dogfood every rule you teach:** Check every model answer in Fix blocks AND
   the Answer Key against the booklet's own test/chant. If the booklet says "Put
   clue words in quotation marks — no quote, no point", every model answer must
   quote with quotation marks. If it says "Every answer must pass the So Test (so
   or because)", every listed item's sample answer must contain `so` or `because`.
   If item N tells the child to cross out a detail (e.g., age), item N+1's sample
   must not re-include it.
3. **Every explanation matches the text verbatim:** In Answer Key "Why it's right"
   cells, verify claims against the exact wording of the passage/option (never claim
   detail B is "already inside sentence A" unless sentence A actually states it).
   Ensure visual markers match prose (if a table says `(the bold three)`, count
   three bold items).
4. **Verbatim student quotes stay identical across pages:** The child's quoted
   answer in `How You Did`, Fix blocks, Warm-Up answers, and the Chinese parent
   page must match word-for-word.
5. **Parent page synced to final practice set:** Re-check every question number
   cited on the Chinese parent page (e.g., which items are open-ended vs. fixed
   word-box sorting) after finalizing practice items.

## Answer key page (always the LAST page)

- 3-column table: `#` (8%) | `Answer` (18–22%) | `Why it's right` (rest).
- Opening note: "For checking after you finish. No peeking!"
- Closing `.tip` "How did it go?": a 3-tier encouraging rubric
  (top tier = named mastery, e.g. "zone master", "last-step master";
  mid = "strong, reread X once";
  low = "no problem — reread section N, redo the Fixes, try again tomorrow").
- Never shame a low tier; always end "You've got this!"

## Parent summary page (Chinese, just before the answer key)

One page, for the adult, structure:
1. 一句话总评（先肯定：做对了什么，错题集中在哪个知识点）
2. 错题模式表：`题目 | 孩子的答案 | 正确答案 | 错误模式`
3. 共性问题归纳（1–2 段）：错误的根源是什么、为什么这类题容易错
4. 家庭辅导建议（3 条具体可操作的：怎么做、练什么、注意什么）
5. 使用建议：先让孩子独立读前几节并完成练习，再一起核对答案页

Keep it compact (the page must not overflow); use the same table styles.

## Language configuration

Default: English kid pages + Chinese parent page + English answer key. If the user's
child studies in another language, mirror the source material's language for the kid
pages. Section titles are data, not template constants — translate accordingly
(但家长页固定用中文，除非用户另有说明).
