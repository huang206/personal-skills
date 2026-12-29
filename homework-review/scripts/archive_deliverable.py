#!/usr/bin/env python3
"""archive_deliverable.py — organize homework-review deliverables into a clean archive.

Canonical archive layout (under $HR_ARCHIVE_DIR, default ~/homework-review):
    <archive-root>/
      INDEX.md
      <subject>/
        <YYYY-MM-DD>/
          <topic>-<YYYY-MM-DD>.pdf
          <topic>-<YYYY-MM-DD>.html
          report-<YYYY-MM-DD>-<topic>.md   (optional)

For multi-child households, pass --child <name> to archive under
`<archive-root>/<child>/<subject>/<YYYY-MM-DD>/`.

Only clean deliverables (.pdf, .html, .md) are accepted; scratch files
(.py, .jpg, .heic, .json, previews/, work*/) are rejected so the archive stays
free of build artifacts. After copying, INDEX.md is regenerated automatically.

Usage:
    python3 archive_deliverable.py --subject language-arts --date 2026-12-28 booklet.pdf booklet.html
    python3 archive_deliverable.py --reindex [--archive-dir ~/homework-review]
"""
from datetime import date as dt_date
import html as html_mod
import os
import re
import shutil
import sys

ALLOWED_EXTS = {".pdf", ".html", ".md"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SUBJECT_LABELS = {
    "math": "Math",
    "language-arts": "Language Arts",
    "science": "Science",
    "social-studies": "Social Studies",
    "chinese": "Chinese",
}


def normalize_slug(raw):
    slug = re.sub(r"[^a-z0-9]+", "-", (raw or "").strip().lower()).strip("-")
    if not slug or not SLUG_RE.match(slug):
        raise ValueError(f"Invalid subject/child slug: {raw!r}")
    return slug


def resolve_archive_root(archive_dir=None, child=None):
    base = archive_dir or os.environ.get("HR_ARCHIVE_DIR") or os.path.expanduser("~/homework-review")
    base = os.path.abspath(os.path.expanduser(base))
    if child:
        base = os.path.join(base, normalize_slug(child))
    return base


def _extract_html_title(html_path):
    try:
        with open(html_path, "r", encoding="utf-8", errors="ignore") as f:
            head = f.read(4096)
        m = re.search(r"<title>(.*?)</title>", head, re.I | re.S)
        if m:
            return re.sub(r"\s+", " ", html_mod.unescape(m.group(1))).strip()
    except OSError:
        pass
    return ""


def rebuild_index(archive_root):
    """Scan `<archive_root>/<subject>/<YYYY-MM-DD>/` and write `<archive_root>/INDEX.md`."""
    os.makedirs(archive_root, exist_ok=True)
    subjects = []
    for entry in sorted(os.listdir(archive_root)):
        if entry.startswith(".") or entry.startswith("_"):
            continue
        sp = os.path.join(archive_root, entry)
        if not os.path.isdir(sp):
            continue
        dates = []
        for sub in sorted(os.listdir(sp), reverse=True):
            dp = os.path.join(sp, sub)
            if DATE_RE.match(sub) and os.path.isdir(dp):
                files = sorted(
                    f for f in os.listdir(dp)
                    if os.path.isfile(os.path.join(dp, f))
                    and os.path.splitext(f)[1].lower() in ALLOWED_EXTS
                )
                if files:
                    dates.append((sub, files))
        if dates:
            subjects.append((entry, dates))

    lines = [
        "# Homework Review Archive",
        "",
        "Canonical archive organized by `<subject>/<YYYY-MM-DD>/`. "
        "Maintained automatically by `scripts/archive_deliverable.py`.",
        "",
    ]

    total_pdfs = 0
    total_sessions = 0
    for subj, dates in subjects:
        label = SUBJECT_LABELS.get(subj, subj.replace("-", " ").title())
        lines.append(f"## {label} (`{subj}/`)")
        lines.append("")
        lines.append("| Date | Deliverables | Notes / Reports |")
        lines.append("|---|---|---|")
        for d_str, files in dates:
            total_sessions += 1
            pdfs = [f for f in files if f.lower().endswith(".pdf")]
            htmls = {os.path.splitext(f)[0]: f for f in files if f.lower().endswith(".html")}
            mds = [f for f in files if f.lower().endswith(".md")]
            total_pdfs += len(pdfs)

            deliverable_parts = []
            used_html_stems = set()
            for pdf in pdfs:
                stem = os.path.splitext(pdf)[0]
                rel_pdf = f"{subj}/{d_str}/{pdf}"
                rel_pdf_url = rel_pdf.replace(" ", "%20")
                item = f"[{pdf}]({rel_pdf_url})"
                if stem in htmls:
                    used_html_stems.add(stem)
                    rel_html = f"{subj}/{d_str}/{htmls[stem]}".replace(" ", "%20")
                    title = _extract_html_title(os.path.join(archive_root, subj, d_str, htmls[stem]))
                    if title:
                        item = f"**{title}** ([PDF]({rel_pdf_url}) · [HTML]({rel_html}))"
                    else:
                        item = f"{stem} ([PDF]({rel_pdf_url}) · [HTML]({rel_html}))"
                deliverable_parts.append(item)

            for stem, hfile in sorted(htmls.items()):
                if stem in used_html_stems:
                    continue
                rel_html = f"{subj}/{d_str}/{hfile}".replace(" ", "%20")
                title = _extract_html_title(os.path.join(archive_root, subj, d_str, hfile))
                label_h = f"**{title}** ([HTML]({rel_html}))" if title else f"[{hfile}]({rel_html})"
                deliverable_parts.append(label_h)

            md_parts = [
                f"[{m}]({(subj + '/' + d_str + '/' + m).replace(' ', '%20')})"
                for m in mds
            ]
            deliv_cell = "<br>".join(deliverable_parts) if deliverable_parts else "—"
            md_cell = "<br>".join(md_parts) if md_parts else "—"
            lines.append(f"| {d_str} | {deliv_cell} | {md_cell} |")
        lines.append("")

    lines.append(f"Total: {total_sessions} session(s), {total_pdfs} PDF(s).")
    lines.append("")

    index_path = os.path.join(archive_root, "INDEX.md")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return index_path, total_sessions, total_pdfs


def main():
    args = sys.argv[1:]
    subject = None
    date_str = None
    child = None
    archive_dir = None
    reindex_only = False
    files = []

    it = iter(args)
    for a in it:
        if a in ("--subject", "-s"):
            subject = next(it, None)
        elif a in ("--date", "-d"):
            date_str = next(it, None)
        elif a == "--child":
            child = next(it, None)
        elif a == "--archive-dir":
            archive_dir = next(it, None)
        elif a == "--reindex":
            reindex_only = True
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            files.append(a)

    root = resolve_archive_root(archive_dir=archive_dir, child=child)

    if reindex_only:
        idx, n_sess, n_pdf = rebuild_index(root)
        print(f"[archive] rebuilt {idx} ({n_sess} sessions, {n_pdf} PDFs)")
        return 0

    if not subject or not files:
        print("FAIL: --subject <slug> and at least one deliverable file (.pdf/.html/.md) are required.")
        print(__doc__)
        return 1

    try:
        subj_slug = normalize_slug(subject)
    except ValueError as e:
        print(f"FAIL: {e}")
        return 1

    d_str = date_str or dt_date.today().isoformat()
    if not DATE_RE.match(d_str):
        print(f"FAIL: --date must be YYYY-MM-DD (got {d_str!r})")
        return 1

    # Validate every input file BEFORE copying anything
    validated = []
    for f in files:
        src = os.path.abspath(os.path.expanduser(f))
        if not os.path.isfile(src):
            print(f"FAIL: file not found (or is a directory): {f}")
            return 1
        ext = os.path.splitext(src)[1].lower()
        if ext not in ALLOWED_EXTS:
            print(
                f"FAIL: rejected non-deliverable '{os.path.basename(src)}' ({ext or 'no ext'}). "
                f"Only {', '.join(sorted(ALLOWED_EXTS))} belong in the archive; keep scratch in /tmp."
            )
            return 1
        validated.append(src)

    target_dir = os.path.join(root, subj_slug, d_str)
    os.makedirs(target_dir, exist_ok=True)

    archived = []
    for src in validated:
        dst = os.path.join(target_dir, os.path.basename(src))
        if os.path.abspath(src) != os.path.abspath(dst):
            shutil.copy2(src, dst)
        archived.append(dst)

    idx, n_sess, n_pdf = rebuild_index(root)
    for dst in archived:
        print(f"[archive] {dst}")
    print(f"[archive] updated {idx} ({n_sess} sessions, {n_pdf} PDFs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
