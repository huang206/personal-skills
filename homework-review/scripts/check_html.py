#!/usr/bin/env python3
"""check_html.py — static pre-flight QA gate for homework-review HTML booklets.

Catches mechanical defects before rendering to PDF:
  1. CSS selector tag/class mismatches (e.g. `table.grablab td` when HTML has
     `<td class="grablab">` and never `<table class="grablab">`).
  2. Missing or misnumbered `<div class="pg-num">N / Total</div>` across `.cover`
     and `.page` containers.
  3. Duplicate `Part A/B/C/D` headings (unless marked `(continued)` / `cont.`).
  4. Multiple-choice spoilers where follow-up `.wline-label` / `.part` prompts
     pre-label N-1 of the N options (giving away the omitted correct choice).
  5. Answer Key `Pts` / `Points` column sum vs. claimed total points in the
     practice header or closing "How did it go?" rubric.
  6. Color emoji in body text (rule 4: plain-text symbols only).
  7. Unfilled template placeholders (skipped when --allow-placeholders is set).

Usage:
    python3 check_html.py booklet.html [--allow-placeholders] [--print-expected-pages]
Exit 0 = pass, 1 = hard fail.
"""
import html as html_mod
from html.parser import HTMLParser
import re
import sys

CIRCLED_OPTS = ["Ⓐ", "Ⓑ", "Ⓒ", "Ⓓ", "Ⓔ", "Ⓕ"]
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F6FF"
    "\U0001F700-\U0001FAFF"
    "\U00002702-\U00002705"
    "\U0000274C\U0000274E"
    "\U0001F900-\U0001F9FF"
    "]"
)
PLACEHOLDER_PATTERNS = [
    r"\[What happened\?\]",
    r"\[How to do it\]",
    r"\[Metaphor Name\]",
    r"\[subtitle\]",
    r"My Something\s*Review",
]


class _TagClassCollector(HTMLParser):
    """Collects (tag, classes) for every element in <body> and extracts <style> blocks."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_style = False
        self.in_body = False
        self.styles = []
        self.class_tags = {}  # class_name -> set of lowercase tag names
        self.body_text_chunks = []
        self._skip_text_depth = 0

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if t == "style":
            self.in_style = True
            self._skip_text_depth += 1
            return
        if t in ("script", "svg"):
            self._skip_text_depth += 1
        if t == "body":
            self.in_body = True
        if self.in_body:
            for k, v in attrs:
                if k.lower() == "class" and v:
                    for cls in v.split():
                        self.class_tags.setdefault(cls, set()).add(t)

    def handle_endtag(self, tag):
        t = tag.lower()
        if t == "style":
            self.in_style = False
            self._skip_text_depth = max(0, self._skip_text_depth - 1)
        elif t in ("script", "svg"):
            self._skip_text_depth = max(0, self._skip_text_depth - 1)
        elif t == "body":
            self.in_body = False

    def handle_data(self, data):
        if self.in_style:
            self.styles.append(data)
        elif self.in_body and self._skip_text_depth == 0:
            self.body_text_chunks.append(data)


def _strip_comments(html):
    return re.sub(r"<!--.*?-->", "", html, flags=re.S)


def _strip_tags(fragment):
    txt = html_mod.unescape(re.sub(r"<[^>]+>", " ", fragment))
    return re.sub(r"\s+", " ", txt).strip()


def _extract_top_pages(html_no_comments):
    """Return list of (kind, inner_html) for top-level <div class='cover|page'> blocks."""
    pages = []
    # Match opening div tags with class cover or page
    pat = re.compile(r'<div\b[^>]*\bclass="([^"]*)"[^>]*>', re.I)
    pos = 0
    while True:
        m = pat.search(html_no_comments, pos)
        if not m:
            break
        classes = set(m.group(1).split())
        if not (classes & {"cover", "page"}):
            pos = m.end()
            continue
        kind = "cover" if "cover" in classes else "page"
        # Find matching </div> via tag depth scan
        depth = 1
        scan = m.end()
        div_tok = re.compile(r"<(/?)div\b[^>]*>", re.I)
        end_pos = len(html_no_comments)
        for dm in div_tok.finditer(html_no_comments, scan):
            if dm.group(1) == "/":
                depth -= 1
                if depth == 0:
                    end_pos = dm.start()
                    pos = dm.end()
                    break
            else:
                depth += 1
        else:
            pos = end_pos
        pages.append((kind, html_no_comments[m.end():end_pos]))
    return pages


def _check_css_tag_class_mismatches(collector):
    """Flag CSS rules like `table.grablab td` when `.grablab` is only on `<td>`."""
    issues = []
    css = re.sub(r"/\*.*?\*/", "", "\n".join(collector.styles), flags=re.S)
    # Remove @font-face / @page blocks
    css = re.sub(r"@[a-zA-Z-]+[^{]*\{[^}]*\}", "", css, flags=re.S)
    # Extract selector headers before `{`
    seen = set()
    for block in re.finditer(r"([^{}]+)\{", css):
        header = block.group(1)
        for sel in header.split(","):
            for m in re.finditer(r"(?<![.\-#a-zA-Z0-9_])([a-zA-Z][a-zA-Z0-9]*)\.([a-zA-Z0-9_-]+)", sel):
                tag, cls = m.group(1).lower(), m.group(2)
                used_on = collector.class_tags.get(cls)
                if used_on and tag not in used_on:
                    key = (tag, cls, tuple(sorted(used_on)))
                    if key not in seen:
                        seen.add(key)
                        issues.append(
                            f"CSS_SELECTOR_MISMATCH: selector '{tag}.{cls}' matches nothing "
                            f"because class '{cls}' is only used on <{'>, <'.join(sorted(used_on))}>"
                        )
    return issues


def _check_page_numbers(pages):
    issues = []
    total = len(pages)
    if total == 0:
        return ["PAGE_STRUCTURE_FAIL: no <div class='cover'> or <div class='page'> found"]
    pg_re = re.compile(r'<div\b[^>]*\bclass="[^"]*\bpg-num\b[^"]*"[^>]*>(.*?)</div>', re.I | re.S)
    for idx, (kind, content) in enumerate(pages, 1):
        m = pg_re.search(content)
        if not m:
            issues.append(f"PG_NUM_FAIL: {kind} #{idx} is missing <div class=\"pg-num\">{idx} / {total}</div>")
            continue
        label = _strip_tags(m.group(1))
        m_num = re.match(r"^(\d+)\s*/\s*(\d+)$", label)
        if not m_num:
            issues.append(f"PG_NUM_FAIL: page #{idx} has invalid .pg-num '{label}' (expected '{idx} / {total}')")
        else:
            n_val, t_val = int(m_num.group(1)), int(m_num.group(2))
            if n_val != idx or t_val != total:
                issues.append(f"PG_NUM_FAIL: page #{idx} has .pg-num '{label}' (expected '{idx} / {total}')")
    return issues


def _normalize_part_subtitle(txt, letter):
    # Strip leading "5. Your Turn ·" / "Part X" / parentheticals / punctuation
    after = re.split(rf"\bPart\s+{letter}\b", txt, maxsplit=1)[-1]
    after = re.sub(r"\([^)]*\)", "", after)
    after = re.sub(r"no peeking.*", "", after, flags=re.I)
    after = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", " ", after).strip().lower()
    return after


def _check_duplicate_parts(pages):
    issues = []
    part_seen = {}  # "A" -> (page_idx, heading_text, norm_subtitle)
    last_letter = None
    h_re = re.compile(r"<h[12]\b[^>]*>(.*?)</h[12]>", re.I | re.S)
    for idx, (_, content) in enumerate(pages, 1):
        for hm in h_re.finditer(content):
            txt = _strip_tags(hm.group(1))
            pm = re.search(r"\bPart\s+([A-Z])\b", txt)
            if not pm:
                continue
            letter = pm.group(1)
            is_cont = bool(re.search(r"\bcont(?:inued|\.)\b", txt, re.I))
            norm_sub = _normalize_part_subtitle(txt, letter)
            if letter in part_seen:
                prev_idx, prev_txt, prev_sub = part_seen[letter]
                if not is_cont:
                    out_of_order = (last_letter is not None and last_letter != letter)
                    diff_title = (norm_sub != prev_sub)
                    if out_of_order or diff_title:
                        issues.append(
                            f"DUPLICATE_PART_HEADING: 'Part {letter}' appears on page {prev_idx} "
                            f"('{prev_txt}') and again on page {idx} ('{txt}') without '(continued)'"
                        )
            else:
                part_seen[letter] = (idx, txt, norm_sub)
            last_letter = letter
    return issues


def _check_mc_spoilers(pages):
    """Detect MC blocks where follow-up labels list N-1 of the N options."""
    issues = []
    q_re = re.compile(r'<div\b[^>]*\bclass="[^"]*\bq\b[^"]*"[^>]*>', re.I)
    label_re = re.compile(
        r'<p\b[^>]*\bclass="[^"]*\b(?:wline-label|part)\b[^"]*"[^>]*>(.*?)</p>',
        re.I | re.S,
    )
    for idx, (_, content) in enumerate(pages, 1):
        for qm in q_re.finditer(content):
            # Extract balanced div.q
            depth = 1
            div_tok = re.compile(r"<(/?)div\b[^>]*>", re.I)
            q_end = len(content)
            for dm in div_tok.finditer(content, qm.end()):
                if dm.group(1) == "/":
                    depth -= 1
                    if depth == 0:
                        q_end = dm.start()
                        break
                else:
                    depth += 1
            q_html = content[qm.end():q_end]
            opts_match = re.search(r'<p\b[^>]*\bclass="[^"]*\bopts\b[^"]*"[^>]*>(.*?)</p>', q_html, re.I | re.S)
            if not opts_match:
                continue
            opts_text = _strip_tags(opts_match.group(1))
            present_circled = [c for c in CIRCLED_OPTS if c in opts_text]
            if len(present_circled) < 3:
                continue
            # Check follow-up labels after opts
            after_opts = q_html[opts_match.end():]
            label_opts = []
            for lm in label_re.finditer(after_opts):
                lt = _strip_tags(lm.group(1))
                if lt in present_circled:
                    label_opts.append(lt)
            if len(set(label_opts)) == len(present_circled) - 1:
                omitted = [c for c in present_circled if c not in label_opts][0]
                issues.append(
                    f"MC_SPOILER: page {idx} question lists follow-up labels "
                    f"{'/'.join(label_opts)} out of {'/'.join(present_circled)}, revealing {omitted}"
                )
    return issues


def _check_answer_key_points(pages):
    """If the Answer Key table has a Pts/Points column, verify sum matches claimed totals."""
    issues = []
    if not pages:
        return issues
    last_idx = len(pages)
    last_html = pages[-1][1]
    if not re.search(r"Answer\s+Key", last_html, re.I):
        return issues

    # Look for a table whose header contains Pts or Points
    tab_m = re.search(r"<table\b[^>]*>(.*?)</table>", last_html, re.I | re.S)
    if not tab_m:
        return issues
    rows = re.findall(r"<tr\b[^>]*>(.*?)</tr>", tab_m.group(1), re.I | re.S)
    if len(rows) < 2:
        return issues
    ths = [_strip_tags(h) for h in re.findall(r"<th\b[^>]*>(.*?)</th>", rows[0], re.I | re.S)]
    pts_col = None
    for ci, h in enumerate(ths):
        if re.fullmatch(r"pts?\.?|points?|分值?", h.strip(), re.I):
            pts_col = ci
            break
    if pts_col is None:
        return issues

    pts_sum = 0.0
    parsed_rows = 0
    for r in rows[1:]:
        tds = [_strip_tags(d) for d in re.findall(r"<td\b[^>]*>(.*?)</td>", r, re.I | re.S)]
        if pts_col < len(tds):
            m = re.match(r"^(\d+(?:\.\d+)?)$", tds[pts_col].strip())
            if m:
                pts_sum += float(m.group(1))
                parsed_rows += 1
    if parsed_rows == 0:
        return issues

    pts_str = str(int(pts_sum)) if pts_sum.is_integer() else str(pts_sum)

    # Check Answer Key .tip for "N points" or "A–B" top bracket
    tip_m = re.search(r'<div\b[^>]*\bclass="[^"]*\btip\b[^"]*"[^>]*>(.*?)</div>', last_html, re.I | re.S)
    if tip_m:
        tip_txt = _strip_tags(tip_m.group(1))
        for pm in re.finditer(r"(\d+(?:\.\d+)?)\s*points?\s*(?:in all|total)", tip_txt, re.I):
            claimed = float(pm.group(1))
            if abs(claimed - pts_sum) > 1e-6:
                issues.append(
                    f"POINTS_MISMATCH: page {last_idx} Answer Key Pts column sums to {pts_str}, "
                    f"but rubric claims '{pm.group(0)}'"
                )
        bm = re.search(r"(\d+)\s*[–-]\s*(\d+)\s*(?:points?)?:", tip_txt)
        if bm:
            hi = float(bm.group(2))
            if abs(hi - pts_sum) > 1e-6:
                issues.append(
                    f"POINTS_MISMATCH: page {last_idx} Answer Key Pts column sums to {pts_str}, "
                    f"but top rubric tier ends at {bm.group(2)} ('{bm.group(0)}')"
                )

    # Check practice section header "(N points)"
    for idx, (_, content) in enumerate(pages[:-1], 1):
        for hm in re.finditer(r"<h1\b[^>]*>(.*?)</h1>", content, re.I | re.S):
            htxt = _strip_tags(hm.group(1))
            if re.search(r"Your\s+Turn", htxt, re.I):
                pm = re.search(r"\((\d+(?:\.\d+)?)\s*points?\)", htxt, re.I)
                if pm and abs(float(pm.group(1)) - pts_sum) > 1e-6:
                    issues.append(
                        f"POINTS_MISMATCH: page {idx} header claims '({pm.group(1)} points)', "
                        f"but Answer Key Pts column sums to {pts_str}"
                    )
    return issues


def _check_emoji_and_placeholders(collector, allow_placeholders):
    issues = []
    body_text = "\n".join(collector.body_text_chunks)
    em = EMOJI_RE.findall(body_text)
    if em:
        uniq = "".join(sorted(set(em)))
        issues.append(f"EMOJI_FAIL: color emoji found in HTML body ({uniq}); use plain-text symbols")
    if not allow_placeholders:
        for pat in PLACEHOLDER_PATTERNS:
            m = re.search(pat, body_text)
            if m:
                issues.append(f"PLACEHOLDER_FAIL: unfilled template placeholder found: '{m.group(0)}'")
    return issues


def main():
    args = sys.argv[1:]
    allow_placeholders = False
    print_expected = False
    clean = []
    for a in args:
        if a == "--allow-placeholders":
            allow_placeholders = True
        elif a == "--print-expected-pages":
            print_expected = True
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            clean.append(a)
    if not clean:
        print(__doc__)
        return 1

    html_path = clean[0]
    with open(html_path, "r", encoding="utf-8") as f:
        raw = f.read()

    no_comments = _strip_comments(raw)
    collector = _TagClassCollector()
    collector.feed(no_comments)
    pages = _extract_top_pages(no_comments)

    if print_expected:
        print(len(pages))
        return 0

    issues = []
    issues.extend(_check_css_tag_class_mismatches(collector))
    issues.extend(_check_page_numbers(pages))
    issues.extend(_check_duplicate_parts(pages))
    issues.extend(_check_mc_spoilers(pages))
    issues.extend(_check_answer_key_points(pages))
    issues.extend(_check_emoji_and_placeholders(collector, allow_placeholders))

    print(f"[check_html] file: {html_path}  expected_pages: {len(pages)}")
    if issues:
        for iss in issues:
            print(f"  FAIL: {iss}")
        print(f"[check_html] RESULT: FAIL ({len(issues)} issue(s))")
        return 1

    print("[check_html] RESULT: PASS (CSS selectors, pg-num, parts, spoilers, points, emoji OK)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
