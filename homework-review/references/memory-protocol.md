# Memory Protocol — the learning profile file

The skill maintains ONE persistent memory file that accumulates knowledge points
and the child's weak areas across sessions.

**Golden rule: the memory RECORDS, it never intervenes.** Do not change any
booklet content based on memory unless the user explicitly asks for review/history.

## Location

- Default (single child): `~/.homework-review/memory.md` (survives skill upgrades/reinstalls)
- Multi-child households: pass `HR_MEMORY=~/.homework-review/<child>/memory.md` (or ask
  the child's name on first use when multiple children exist) so mastery tables and
  practice-dedup logs never mix across children.
- Override: environment variable `HR_MEMORY=/path/to/file.md`
- Auto-created with the template below on first use. Never delete or truncate it;
  only append sessions and update table rows.

## File format

Knowledge points are GROUPED BY SUBJECT: under `## Mastery Overview` there is one
`### <Subject>` sub-table per subject (subject slugs match the Session Log's
`· <subject> ·` field, e.g. `math`, `language-arts`, `science`). Each sub-table has
NO Subject column — the heading carries it.

```markdown
# Learning Profile — 学习档案
Maintained automatically by homework-review. Last updated: YYYY-MM-DD.

## Mastery Overview — 知识点掌握总表（按学科分组 · grouped by subject）

### Math 数学

| Knowledge point (双语) | First seen | Last seen | Status | Misses | Error pattern |
|---|---|---|---|---|---|
| Rounding to nearest thousand 四舍五入到千位 | 2026-09-01 | 2026-09-03 | improving | 3 | picks by leading digit; forgets to round up |

### Language Arts 英语语法

| Knowledge point (双语) | First seen | Last seen | Status | Misses | Error pattern |
|---|---|---|---|---|---|
| Conjunction logic 连词逻辑 (and/but/or/so/because) | 2026-09-04 | 2026-09-04 | new | 5 | so/because direction reversed |

## Session Log — 会话记录

### YYYY-MM-DD · <subject> · <unit/topic>
- Source: <worksheet/test name if known>, score if visible
- Errors: <the confirmed error table from Phase 2, condensed>
- Root cause: <the named pattern(s), one line each>
- What went right: <strengths, one line>
- Metaphor used: <e.g. "KEEP-LOOK-CHANGE chant"> (note if it seemed to help)
- Practice items used: <each generated item's key parameters, compact —
  e.g. "6×37, 5×68, 3×79, 7×56; MC: which rounds to 7,000 (6,530); greatest→8,499;
  find-mistake: 5×47=255"> (REQUIRED — feeds future dedup)
- Practice: <N items generated; scores backfilled when the user reports>
```

## When to read

At Phase 0 (Intake), right after identifying subject/grade: read the memory file
if it exists. Use it ONLY as background understanding — e.g., recognizing that a
"new" error is actually the same old pattern resurfacing (which sharpens your
Phase 2/3 analysis), or reusing a metaphor that worked before.

## When to write (mandatory, before delivery)

At Phase 6, after the PDF is generated and passes QA, update the memory:

1. **Append a session entry** to the Session Log (format above).
2. **Update the Mastery Overview**, row per knowledge point involved THIS session.
   Rows live under the matching `### <Subject>` sub-table (grouped by subject):
   - New point → add a row (`Status: new`, `Misses: 1`) in the correct subject's
     sub-table; if that subject has no sub-table yet, create one (`### Math 数学`,
     `### Language Arts 英语语法`, …) under `## Mastery Overview`.
   - Existing point → update `Last seen`, increment `Misses` if the child erred
     again, keep `First seen`. Never move a point between subject sub-tables.
   - **Status transitions:** `new → improving` when the same point reappears with
     fewer/different errors or the user reports most practice items correct;
     `→ mastered` only when the user explicitly reports success (e.g., "做对了",
     "全对", a later test shows the point correct) — never assume mastery from
     your own booklet alone.
   - Do not duplicate rows for the same knowledge point; match on the knowledge
     point name (keep names stable — reuse the existing wording from the table).
3. Update the `Last updated` date in the header.

If the user later reports practice scores ("他做对了10道里的9道"), backfill that
session's Practice line and adjust Status accordingly.

## What must NOT happen

- **No automatic review items.** A booklet's practice set targets ONLY the current
  homework's errors — never inject items from past weak points on your own
  initiative.
- **No automatic trend commentary.** The parent page does not get a
  "compared to last time" note unless the user asks.
- Memory contents are never shown to the child.

**Sole permitted generation-time use: the dedup check.** When designing practice
(Phase 3), you MAY read past "Practice items used" lines to avoid reusing a
parameter set the child has already seen — same skills, fresh numbers/sentences.
This check only swaps parameters; it never adds topics, items, or commentary.

## Score backfill (the loop that keeps statuses honest)

The delivery message always ends with an invitation to report results (see
SKILL.md Phase 6). When the user replies with results:

1. Find the most recent matching session entry; rewrite its `Practice:` line with
   the outcome (e.g. "12 items, 9 correct — missed #4, #11").
2. Update the Mastery Overview rows for the knowledge points those missed items
   test: increment `Misses` if the pattern repeated, advance `Status`
   (new → improving) if most items were correct, and only set `mastered` when the
   user reports full success on that point.
3. Offer (do not auto-generate) a small variant worksheet for the missed patterns,
   with fresh parameters per the dedup rule.

## When the user DOES ask for review/history

Trigger phrases: "加历史回顾", "复习之前的", "把以前错的也出点题", "make a review
sheet", "include past weak points", "出一份复习卷". Then:

1. Read the Mastery Overview; select rows with `Status` ≠ mastered, prioritized by
   recency and miss count (3–8 knowledge points is typical).
2. Build a REVIEW booklet: same template, but section 1 becomes "What We're
   Reviewing" (from the memory table), fixes reference the original sessions'
   error patterns, and practice spans all selected points.
3. Mark the booklet's practice items with the session dates they came from
   (small gray text, e.g. "from Sep 1") so the parent sees the lineage.
4. Still update the memory afterwards (a review session is a session).
