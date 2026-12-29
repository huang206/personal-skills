#!/usr/bin/env python3
"""selftest.py — one-command install verification for homework-review.

Verifies, on any platform (Windows: python/py; macOS/Linux/Docker: python3):
  1. Python dependencies present (pillow, pillow-heif optional for HEIC,
     pymupdf or pypdf+pdftoppm for full QA)
  2. Fonts available in assets/fonts (static trio or variable fallback)
  3. A renderer exists (Node+playwright or Chromium/Edge/headless-shell)
  4. Full build pipeline works: template copied to a temp dir, make_pdf.py renders
     a PDF and passes the QA gate (--allow-low-fill for placeholder template)
  5. Image ingestion & crop scripts work on synthetic PNGs in a temp dir

Usage:  python3 tests/selftest.py
Exit 0 = core pipeline working; 1 = something to fix (messages explain what).
"""
import os
import shutil
import subprocess
import sys
import tempfile

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(SKILL_DIR, "scripts")
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

from render_browser import find_browser  # noqa: E402
from setup_env import has_playwright_node  # noqa: E402

RESULTS = []


def check(name, ok, hint="", warn_only=False):
    RESULTS.append((name, ok, hint, warn_only))
    tag = "OK" if ok else ("WARN" if warn_only else "FAIL")
    print(f"  [{tag}] {name}" + (f" — {hint}" if not ok and hint else ""))


def main():
    print("homework-review self-test")
    print("== 1. Python dependencies ==")
    pil_ok = False
    try:
        __import__("PIL")
        pil_ok = True
    except ImportError:
        pass
    check("pillow importable", pil_ok, "pip install pillow")

    heif_ok = False
    try:
        __import__("pillow_heif")
        heif_ok = True
    except ImportError:
        pass
    check("pillow-heif importable (needed for HEIC)", heif_ok,
          "pip install pillow-heif (optional if inputs are already JPG/PNG)", warn_only=True)

    qa_backend = None
    for mod in ("pymupdf", "fitz"):
        try:
            __import__(mod)
            qa_backend = "pymupdf"
            break
        except ImportError:
            pass
    if not qa_backend:
        try:
            __import__("pypdf")
            if pil_ok and shutil.which("pdftoppm"):
                qa_backend = "pypdf+pdftoppm"
        except ImportError:
            pass
    check(f"PDF QA backend ({qa_backend or 'none'})", bool(qa_backend),
          "pip install pymupdf  (or pypdf + poppler-utils)", warn_only=True)

    print("== 2. Fonts ==")
    fonts = os.path.join(SKILL_DIR, "assets", "fonts")
    static = [w for w in (400, 700, 900)
              if os.path.isfile(os.path.join(fonts, f"NotoSansSC-{w}.ttf"))
              and os.path.getsize(os.path.join(fonts, f"NotoSansSC-{w}.ttf")) > 1_000_000]
    vf = os.path.join(fonts, "NotoSansSC-VF.ttf")
    have_fonts = len(static) == 3 or (os.path.isfile(vf) and os.path.getsize(vf) > 1_000_000)
    check("fonts in assets/fonts", have_fonts,
          f"run: python3 {os.path.join(SCRIPTS, 'setup_env.py')} (network needed once)")

    print("== 3. Renderer ==")
    pw = has_playwright_node()
    browser = find_browser()
    check("renderer available", bool(pw or browser),
          "install playwright (npm i -g playwright && npx playwright install chromium) "
          "or a Chromium browser (Chrome/Edge/headless-shell)")

    print("== 4. Full build (template copy in temp dir -> render -> QA gate) ==")
    with tempfile.TemporaryDirectory(prefix="hr_selftest_") as td:
        tpl_copy = os.path.join(td, "template.html")
        shutil.copyfile(os.path.join(SKILL_DIR, "assets", "template.html"), tpl_copy)
        out = os.path.join(td, "selftest.pdf")
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "make_pdf.py"),
                            tpl_copy, "--output", out, "--allow-low-fill"],
                           capture_output=True, text=True, timeout=300)
        built = os.path.isfile(out) and os.path.getsize(out) > 1024
        check("make_pdf.py produced a PDF", built, r.stdout[-400:] + r.stderr[-400:])
        check("no leaked .render.html beside template",
              not os.path.exists(os.path.join(td, "template.render.html"))
              and not os.path.exists(os.path.join(SKILL_DIR, "assets", "template.render.html")))
        if built:
            gate = subprocess.run([sys.executable, os.path.join(SCRIPTS, "check_pdf.py"),
                                   out, "--allow-low-fill"],
                                  capture_output=True, text=True, timeout=120)
            expected = (0,) if qa_backend else (0, 2)
            check("QA gate passed", gate.returncode in expected,
                  gate.stdout[-400:] + gate.stderr[-200:])

    print("== 5. Image convert & crop smoke test ==")
    if pil_ok:
        from PIL import Image
        with tempfile.TemporaryDirectory(prefix="hr_imgtest_") as td:
            d1 = os.path.join(td, "a")
            d2 = os.path.join(td, "b")
            os.makedirs(d1)
            os.makedirs(d2)
            p1 = os.path.join(d1, "page.png")
            p2 = os.path.join(d2, "page.png")
            Image.new("RGB", (400, 300), "white").save(p1)
            Image.new("RGB", (400, 300), "gray").save(p2)
            work = os.path.join(td, "work")
            c = subprocess.run([sys.executable, os.path.join(SCRIPTS, "convert_images.py"),
                                "-o", work, p1, p2], capture_output=True, text=True, timeout=60)
            conv_ok = (c.returncode == 0
                       and os.path.isfile(os.path.join(work, "page.jpg"))
                       and os.path.isfile(os.path.join(work, "page_2.jpg")))
            check("convert_images.py handles collision", conv_ok, c.stdout + c.stderr)

            cropped = os.path.join(td, "crop.jpg")
            cr = subprocess.run([sys.executable, os.path.join(SCRIPTS, "crop_image.py"),
                                 p1, cropped, "--top", "0.2", "--bottom", "0.6"],
                                capture_output=True, text=True, timeout=60)
            check("crop_image.py produces crop",
                  cr.returncode == 0 and os.path.isfile(cropped), cr.stdout + cr.stderr)

    print("== 6. HTML pre-flight linter regression checks ==")
    with tempfile.TemporaryDirectory(prefix="hr_lint_") as td:
        bad_html = os.path.join(td, "bad.html")
        with open(bad_html, "w", encoding="utf-8") as f:
            f.write("""<!DOCTYPE html><html><head><style>
              table.grablab td { width: 30%; }
            </style></head><body>
            <div class="cover"><div class="pg-num">1 / 3</div></div>
            <div class="page">
              <h1>5. Your Turn (10 points)</h1>
              <h2>Part B · First</h2>
              <h2>Part B · Duplicate</h2>
              <div class="q">
                <p class="opts">Ⓐ one Ⓑ two Ⓒ three Ⓓ four</p>
                <p class="wline-label">Ⓐ</p><p class="wline-label">Ⓒ</p><p class="wline-label">Ⓓ</p>
              </div>
              <table class="grab"><tr><td class="grablab">Who</td><td></td></tr></table>
              <div class="pg-num">2 / 3</div>
            </div>
            <div class="page">
              <h1>Answer Key</h1>
              <table><tr><th>#</th><th>Pts</th><th>Answer</th></tr>
                <tr><td>1</td><td>4</td><td>ok</td></tr></table>
              <div class="tip">10 points in all. 8–10: great.</div>
              <div class="pg-num">3 / 3</div>
            </div>
            </body></html>""")
        lr = subprocess.run([sys.executable, os.path.join(SCRIPTS, "check_html.py"), bad_html],
                            capture_output=True, text=True, timeout=30)
        out_txt = lr.stdout + lr.stderr
        check("check_html catches CSS mismatch, dup Part, MC spoiler, Pts mismatch",
              lr.returncode == 1
              and "CSS_SELECTOR_MISMATCH" in out_txt
              and "DUPLICATE_PART_HEADING" in out_txt
              and "MC_SPOILER" in out_txt
              and "POINTS_MISMATCH" in out_txt,
              out_txt[:400])

    print("== 7. Archive organizer smoke test ==")
    with tempfile.TemporaryDirectory(prefix="hr_arch_") as td:
        src_pdf = os.path.join(td, "sample.pdf")
        src_html = os.path.join(td, "sample.html")
        src_py = os.path.join(td, "scratch.py")
        arch_root = os.path.join(td, "archive")
        with open(src_pdf, "wb") as f:
            f.write(b"%PDF-1.4\n")
        with open(src_html, "w", encoding="utf-8") as f:
            f.write("<html><head><title>Sample Booklet</title></head><body></body></html>")
        with open(src_py, "w", encoding="utf-8") as f:
            f.write("print('scratch')\n")

        ar_ok = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "archive_deliverable.py"),
             "--archive-dir", arch_root, "--subject", "Language Arts",
             "--date", "2026-12-29", src_pdf, src_html],
            capture_output=True, text=True, timeout=30)
        idx_path = os.path.join(arch_root, "INDEX.md")
        check("archive_deliverable organizes into <subject>/<date>/ and writes INDEX.md",
              ar_ok.returncode == 0
              and os.path.isfile(os.path.join(arch_root, "language-arts", "2026-12-29", "sample.pdf"))
              and os.path.isfile(idx_path)
              and "Sample Booklet" in open(idx_path, encoding="utf-8").read(),
              ar_ok.stdout + ar_ok.stderr)

        ar_rej = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "archive_deliverable.py"),
             "--archive-dir", arch_root, "--subject", "math",
             "--date", "2026-12-29", src_py],
            capture_output=True, text=True, timeout=30)
        check("archive_deliverable rejects scratch files (.py)",
              ar_rej.returncode == 1 and "rejected non-deliverable" in (ar_rej.stdout + ar_rej.stderr),
              ar_rej.stdout + ar_rej.stderr)

    fails = [n for n, ok, _, w in RESULTS if not ok and not w]
    warns = [n for n, ok, _, w in RESULTS if not ok and w]
    print(f"\n{len(RESULTS) - len(fails) - len(warns)}/{len(RESULTS)} checks passed"
          + (f", {len(warns)} warning(s)" if warns else "")
          + ("" if not fails else f" — fix: {', '.join(fails)}"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
