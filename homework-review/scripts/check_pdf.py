#!/usr/bin/env python3
"""check_pdf.py — QA gate for homework-review booklets.

Checks:
  1. Page count + per-page fill ratio (bottom-most non-white pixel; pages should
     be 40–100% — spill/overflow pages show up as <40%, blank pages as <5%).
  2. Blank-page detection (always fails).
  3. Text-extraction sanity (a raster-only PDF means a screenshot pipeline ran).
  4. FONT GATE (anti-garble, span-level): every font carrying CJK characters must
     be embedded as a composite font (Type0/CID, Identity-H/Identity-V). Checking
     at the text-span level avoids cross-page skips and avoids false-positives on
     Latin monospace fonts sitting on the Chinese parent page.
  5. PRINTABILITY GATE (printer safety): checks print permissions / no encryption,
     consistent printable page sizes across all pages, all non-Base-14 fonts
     embedded, zero MuPDF parse/render warnings, readable image XObjects, and a
     PostScript/RIP round-trip via pdftops (CUPS/AirPrint filter) plus qpdf/gs
     when installed.
  6. Optional: --pngs DIR exports page previews for a visual pass.
     Optional: --allow-low-fill turns <40% (non-blank) pages into warnings
     instead of hard failures (used by selftest on the placeholder template).

Backends: PyMuPDF (primary), or pypdf + pdftoppm + Pillow (fallback in images
without pymupdf). Exit 0 = pass, 1 = hard fail, 2 = degraded (size check only).

Usage:  python3 check_pdf.py booklet.pdf [--pngs previews/] [--allow-low-fill]
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

FILL_MIN = 0.40
BLANK_MAX = 0.05
# Exclude the bottom 5% strip (~14.8 mm on A4) where `.pg-num` sits (`bottom: 7mm`)
# so page numbers never mask blank or low-fill overflow pages.
FOOTER_EXCLUDE_RATIO = 0.05
CJK_RE = re.compile(r'[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]')
SUBSET_RE = re.compile(r'^[A-Z]{6}\+')
BASE14_FONTS = {
    'Courier', 'Courier-Bold', 'Courier-Oblique', 'Courier-BoldOblique',
    'Helvetica', 'Helvetica-Bold', 'Helvetica-Oblique', 'Helvetica-BoldOblique',
    'Times-Roman', 'Times-Bold', 'Times-Italic', 'Times-BoldItalic',
    'Symbol', 'ZapfDingbats',
}


def _strip_subset(name):
    return SUBSET_RE.sub('', name or '')


def _lookup_font_meta(span_font, by_exact, by_stripped):
    if span_font in by_exact:
        return by_exact[span_font]
    stripped = _strip_subset(span_font)
    if stripped in by_stripped:
        return by_stripped[stripped]
    # PyMuPDF text extraction caps font names at 31 bytes in some builds
    for cand, meta in by_stripped.items():
        if cand.startswith(stripped) or stripped.startswith(cand[:31]):
            return meta
    return None


def _run_pymupdf(pdf, pngs_dir):
    import pymupdf
    if hasattr(pymupdf, "TOOLS"):
        if hasattr(pymupdf.TOOLS, "set_subset_fontnames"):
            pymupdf.TOOLS.set_subset_fontnames(True)
        if hasattr(pymupdf.TOOLS, "mupdf_warnings"):
            pymupdf.TOOLS.mupdf_warnings()  # clear any stale warnings

    doc = pymupdf.open(pdf)
    fills = []
    total_chars = 0
    bad_fonts = []
    seen_bad = set()
    print_issues = []

    if doc.is_encrypted or doc.needs_pass:
        print_issues.append("PDF is encrypted or password-protected")
    elif not (doc.permissions & pymupdf.PDF_PERM_PRINT):
        print_issues.append("PDF disables printing permission")

    ref_size = None
    unembedded_seen = set()
    checked_img_xrefs = set()

    for i, page in enumerate(doc):
        rect = page.rect
        if rect.width <= 0 or rect.height <= 0:
            print_issues.append(f"page {i+1}: invalid page size {rect.width:.1f}x{rect.height:.1f} pt")
        elif ref_size is None:
            ref_size = (rect.width, rect.height)
        elif abs(rect.width - ref_size[0]) > 3.0 or abs(rect.height - ref_size[1]) > 3.0:
            print_issues.append(
                f"page {i+1}: inconsistent page size {rect.width:.1f}x{rect.height:.1f} pt "
                f"(page 1 is {ref_size[0]:.1f}x{ref_size[1]:.1f} pt)")

        pix = page.get_pixmap(dpi=54, alpha=False)
        w, h, nch, samples = pix.width, pix.height, pix.n, pix.samples
        stride = w * nch
        content_h = max(1, int(h * (1.0 - FOOTER_EXCLUDE_RATIO)))
        last_row = 0
        for y in range(content_h - 1, -1, -1):
            row = samples[y * stride:(y + 1) * stride]
            if any(b < 245 for b in row):
                last_row = y + 1
                break
        fills.append(last_row / content_h if content_h else 0.0)

        if pngs_dir:
            os.makedirs(pngs_dir, exist_ok=True)
            page.get_pixmap(dpi=100, alpha=False).save(
                os.path.join(pngs_dir, f'page_{i+1:02d}.png'))

        total_chars += len(page.get_text().strip())

        by_exact = {}
        by_stripped = {}
        for f in page.get_fonts(full=True):
            _, ext, ftype, basefont, name, encoding = f[0], f[1], f[2], f[3], f[4], f[5]
            embedded = ext != 'n/a'
            meta = (basefont or name, ftype, encoding, embedded)
            if basefont:
                by_exact[basefont] = meta
                by_stripped[_strip_subset(basefont)] = meta
            if name:
                by_exact.setdefault(name, meta)
            stripped = _strip_subset(basefont or name)
            if not embedded and stripped not in BASE14_FONTS and stripped not in unembedded_seen:
                unembedded_seen.add(stripped)
                print_issues.append(f"page {i+1}: font '{basefont or name}' is not embedded")

        for img_info in page.get_images(full=True):
            xref = img_info[0]
            if xref in checked_img_xrefs:
                continue
            checked_img_xrefs.add(xref)
            try:
                img_dict = doc.extract_image(xref)
                if not img_dict or not img_dict.get("image"):
                    print_issues.append(f"page {i+1}: image xref {xref} has empty stream")
            except Exception as e:
                print_issues.append(f"page {i+1}: image xref {xref} unreadable ({e})")

        tdict = page.get_text("dict")
        for block in tdict.get("blocks", ()):
            for line in block.get("lines", ()):
                for span in line.get("spans", ()):
                    stext = span.get("text", "")
                    if not stext or not CJK_RE.search(stext):
                        continue
                    sfont = span.get("font", "")
                    meta = _lookup_font_meta(sfont, by_exact, by_stripped)
                    if meta is None:
                        continue
                    bf, ftype, enc, embedded = meta
                    composite = (ftype.startswith('Type0') or 'CID' in ftype
                                 or enc in ('Identity-H', 'Identity-V'))
                    if not composite or not embedded:
                        key = (i + 1, bf, ftype, enc, embedded)
                        if key not in seen_bad:
                            seen_bad.add(key)
                            bad_fonts.append(key)

    if hasattr(pymupdf, "TOOLS") and hasattr(pymupdf.TOOLS, "mupdf_warnings"):
        warns = (pymupdf.TOOLS.mupdf_warnings() or "").strip()
        if warns:
            first_line = warns.splitlines()[0][:200]
            print_issues.append(f"MuPDF parse/render warnings: {first_line}")

    return len(doc), fills, total_chars, bad_fonts, print_issues


def _is_pypdf_font_embedded(font_obj):
    def _has_stream(fd):
        return any(k in fd for k in ('/FontFile', '/FontFile2', '/FontFile3'))
    if '/FontDescriptor' in font_obj:
        if _has_stream(font_obj['/FontDescriptor'].get_object()):
            return True
    if '/DescendantFonts' in font_obj:
        for df_ref in font_obj['/DescendantFonts']:
            df = df_ref.get_object()
            if '/FontDescriptor' in df and _has_stream(df['/FontDescriptor'].get_object()):
                return True
    return False


def _run_pypdf_poppler(pdf, pngs_dir):
    from pypdf import PdfReader
    from PIL import Image

    reader = PdfReader(pdf)
    n = len(reader.pages)
    fills = []
    with tempfile.TemporaryDirectory(prefix="hr_qa_") as td:
        prefix = os.path.join(td, "p")
        subprocess.run(["pdftoppm", "-png", "-r", "54", pdf, prefix],
                       check=True, capture_output=True, text=True, timeout=120)
        pngs = sorted(
            (f for f in os.listdir(td) if f.startswith("p-") and f.endswith(".png")),
            key=lambda f: int(re.search(r"-(\d+)\.png$", f).group(1)),
        )
        for fname in pngs:
            with Image.open(os.path.join(td, fname)) as im:
                im = im.convert("RGB")
                w, h = im.size
                raw = im.tobytes()
                stride = w * 3
                content_h = max(1, int(h * (1.0 - FOOTER_EXCLUDE_RATIO)))
                last_row = 0
                for y in range(content_h - 1, -1, -1):
                    row = raw[y * stride:(y + 1) * stride]
                    if any(b < 245 for b in row):
                        last_row = y + 1
                        break
                fills.append(last_row / content_h if content_h else 0.0)
        if pngs_dir:
            os.makedirs(pngs_dir, exist_ok=True)
            out_prefix = os.path.join(pngs_dir, "page")
            subprocess.run(["pdftoppm", "-png", "-r", "100", pdf, out_prefix],
                           check=True, capture_output=True, text=True, timeout=120)

    total_chars = 0
    bad_fonts = []
    seen_bad = set()
    print_issues = []
    if reader.is_encrypted:
        print_issues.append("PDF is encrypted")
    ref_size = None
    for i, page in enumerate(reader.pages):
        box = page.mediabox
        w_pt, h_pt = float(box.width), float(box.height)
        if w_pt <= 0 or h_pt <= 0:
            print_issues.append(f"page {i+1}: invalid page size {w_pt:.1f}x{h_pt:.1f} pt")
        elif ref_size is None:
            ref_size = (w_pt, h_pt)
        elif abs(w_pt - ref_size[0]) > 3.0 or abs(h_pt - ref_size[1]) > 3.0:
            print_issues.append(f"page {i+1}: inconsistent page size {w_pt:.1f}x{h_pt:.1f} pt")
        page_fonts_checked = set()

        def visitor(text, cm, tm, font_dict, font_size):
            if not text or not CJK_RE.search(text) or not font_dict:
                return
            bf = str(font_dict.get('/BaseFont', '')).lstrip('/')
            ftype = str(font_dict.get('/Subtype', '')).lstrip('/')
            enc = str(font_dict.get('/Encoding', '')).lstrip('/')
            key = (bf, ftype, enc)
            if key in page_fonts_checked:
                return
            page_fonts_checked.add(key)
            embedded = _is_pypdf_font_embedded(font_dict)
            composite = (ftype == 'Type0' or 'CID' in ftype
                         or enc in ('Identity-H', 'Identity-V'))
            if not composite or not embedded:
                bad_key = (i + 1, bf, ftype, enc, embedded)
                if bad_key not in seen_bad:
                    seen_bad.add(bad_key)
                    bad_fonts.append(bad_key)

        txt = page.extract_text(visitor_text=visitor) or ""
        total_chars += len(txt.strip())

    return n, fills, total_chars, bad_fonts, print_issues


def _check_printer_pipeline(pdf):
    """Run external printer/RIP tools (pdftops, qpdf, gs) when available to catch printer failures."""
    issues = []
    tools_used = []

    pdftops = shutil.which("pdftops")
    if pdftops:
        tools_used.append("pdftops")
        with tempfile.TemporaryDirectory(prefix="hr_ps_") as td:
            ps_out = os.path.join(td, "out.ps")
            try:
                r = subprocess.run([pdftops, pdf, ps_out],
                                   capture_output=True, text=True, timeout=120)
                err_lines = [ln.strip() for ln in (r.stderr or "").splitlines()
                             if re.search(r'\b(error|syntax error|corrupt|damaged)\b', ln, re.I)]
                if r.returncode != 0:
                    issues.append(f"pdftops failed (exit {r.returncode}): {(r.stderr or '').strip()[:200]}")
                elif err_lines:
                    issues.append(f"pdftops reported errors: {err_lines[0][:200]}")
                elif not os.path.isfile(ps_out) or os.path.getsize(ps_out) < 512:
                    issues.append("pdftops produced an empty PostScript output")
            except Exception as e:
                issues.append(f"pdftops execution failed: {e}")

    qpdf = shutil.which("qpdf")
    if qpdf:
        tools_used.append("qpdf")
        try:
            r = subprocess.run([qpdf, "--check", pdf],
                               capture_output=True, text=True, timeout=60)
            if r.returncode == 2:
                issues.append(f"qpdf --check failed: {(r.stderr or r.stdout).strip()[:200]}")
        except Exception as e:
            issues.append(f"qpdf execution failed: {e}")

    gs = shutil.which("gs") or shutil.which("gswin64c") or shutil.which("gswin32c")
    if gs:
        tools_used.append("gs")
        try:
            r = subprocess.run([gs, "-q", "-dNOPAUSE", "-dBATCH", "-sDEVICE=nullpage", pdf],
                               capture_output=True, text=True, timeout=120)
            if r.returncode != 0:
                issues.append(f"Ghostscript RIP failed (exit {r.returncode}): {(r.stderr or r.stdout).strip()[:200]}")
        except Exception as e:
            issues.append(f"Ghostscript execution failed: {e}")

    return issues, tools_used


def main():
    args = sys.argv[1:]
    pngs_dir = None
    allow_low_fill = False
    expected_pages = None
    clean = []
    it = iter(args)
    for a in it:
        if a == '--pngs':
            pngs_dir = next(it, 'previews')
        elif a == '--allow-low-fill':
            allow_low_fill = True
        elif a == '--expected-pages':
            val = next(it, None)
            if val is not None and val.isdigit():
                expected_pages = int(val)
        elif a in ('-h', '--help'):
            print(__doc__)
            sys.exit(0)
        else:
            clean.append(a)
    if not clean:
        print(__doc__)
        sys.exit(1)
    pdf = clean[0]
    if not os.path.exists(pdf):
        print(f'FAIL: file not found: {pdf}')
        sys.exit(1)

    backend = None
    try:
        import pymupdf  # noqa: F401
        backend = "pymupdf"
    except ImportError:
        try:
            import fitz as pymupdf  # noqa: F401
            backend = "pymupdf"
        except ImportError:
            try:
                import pypdf  # noqa: F401
                from PIL import Image  # noqa: F401
                if shutil.which("pdftoppm"):
                    backend = "pypdf+pdftoppm"
            except ImportError:
                pass

    if backend is None:
        size = os.path.getsize(pdf)
        print('DEGRADED: neither pymupdf nor pypdf+pdftoppm+pillow is available — only size check possible.')
        print(f'  size: {size/1024:.1f} KB — {"looks non-empty" if size > 1024 else "SUSPICIOUSLY SMALL"}')
        sys.exit(2)

    if backend == "pymupdf":
        n, fills, total_chars, bad_fonts, print_issues = _run_pymupdf(pdf, pngs_dir)
    else:
        n, fills, total_chars, bad_fonts, print_issues = _run_pypdf_poppler(pdf, pngs_dir)

    pipe_issues, pipe_tools = _check_printer_pipeline(pdf)
    print_issues.extend(pipe_issues)

    print(f'file: {pdf}  pages: {n}  size: {os.path.getsize(pdf)/1024:.1f} KB  backend: {backend}')

    hard_fail = False
    blank_pages = []
    low_pages = []
    for i, fill in enumerate(fills):
        if fill < BLANK_MAX:
            flag = '  <-- BLANK PAGE'
            blank_pages.append(i + 1)
        elif fill < FILL_MIN:
            flag = '  <-- LOW FILL (spill or overstuffed section?)' if fill < 0.15 else '  <-- below target'
            low_pages.append(i + 1)
        else:
            flag = ''
        print(f'  page {i+1}: fill {fill*100:.0f}%{flag}')

    if blank_pages:
        print(f'BLANK FAIL: near-empty pages {blank_pages} — remove trailing .page or stray breaks')
        hard_fail = True
    if expected_pages is not None and n != expected_pages:
        print(f'PAGE_COUNT_FAIL: PDF has {n} pages, but HTML defines {expected_pages} .cover/.page containers (content overflowed onto spill page(s))')
        hard_fail = True
    if low_pages:
        msg = f'pages below {FILL_MIN*100:.0f}%: {low_pages} — move/split .page boundaries and re-render'
        if allow_low_fill:
            print(f'FILL WARN (--allow-low-fill): {msg}')
        else:
            print(f'FILL FAIL: {msg}')
            hard_fail = True

    if total_chars < 30:
        print('TEXT FAIL: almost no extractable text — PDF is raster-only (screenshot pipeline?). Re-render with the bundled scripts.')
        hard_fail = True
    else:
        print(f'TEXT: extractable characters ≈ {total_chars} (vector text OK)')

    if bad_fonts:
        print('FONT FAIL: CJK content carried by non-composite / non-embedded fonts:')
        for pg, bf, ft, enc, emb in bad_fonts:
            print(f'  page {pg}: {bf} type={ft} encoding={enc} embedded={emb}')
        print('  -> This PDF will show garbled CJK in strict viewers (Adobe/WPS).')
        print('     Fix: run scripts/setup_env.py (downloads Noto Sans SC), then rebuild with make_pdf.py.')
        hard_fail = True
    else:
        print('FONTS: composite/CID embedding for CJK OK (no garble risk)')

    if print_issues:
        print('PRINT FAIL: printer-compatibility errors detected:')
        for iss in print_issues:
            print(f'  - {iss}')
        print('  -> Physical printers / AirPrint / CUPS may reject this PDF. Fix the source HTML/fonts and re-render.')
        hard_fail = True
    else:
        checked = ", ".join(pipe_tools) if pipe_tools else "internal checks only"
        print(f'PRINT: printable PDF OK (permissions, page sizes, embedded fonts, streams, {checked})')

    if hard_fail:
        print('RESULT: FAIL')
        sys.exit(1)
    print('RESULT: PASS' + (' (with low-fill warnings above)' if low_pages else ''))
    sys.exit(0)


if __name__ == '__main__':
    main()
