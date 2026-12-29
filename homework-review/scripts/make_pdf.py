#!/usr/bin/env python3
"""make_pdf.py — one-command cross-platform build: fonts → render → QA.

Steps:
  1. Inject the Noto Sans SC fonts (from assets/fonts/) as base64 data-URI
     @font-face rules into a temporary HTML copy (never polluting the source or
     skill directory unless --keep-render-html is passed).
  2. Render via Node+playwright (scripts/render_pdf.js); on any failure, fall
     back to the system/cache browser (scripts/render_browser.py).
  3. Run the QA gate (scripts/check_pdf.py) and summarize.

Usage:
    python3 scripts/make_pdf.py booklet.html --output booklet.pdf [--allow-low-fill] [--keep-render-html]
Windows: use `python` / `py` instead of `python3`.
"""
import base64
import os
import shutil
import subprocess
import sys
import tempfile

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(SKILL_DIR, "scripts")
FONTS_DIR = os.path.join(SKILL_DIR, "assets", "fonts")
STATIC_WEIGHTS = (400, 700, 900)


def build_font_css():
    """Return (<style> body, static_count) embedding local fonts, or ('', count) if missing."""
    faces = []
    static = {}
    for w in STATIC_WEIGHTS:
        p = os.path.join(FONTS_DIR, f"NotoSansSC-{w}.ttf")
        if os.path.isfile(p) and os.path.getsize(p) > 1_000_000:
            static[w] = p
    if len(static) == len(STATIC_WEIGHTS):
        for w, p in static.items():
            with open(p, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            faces.append(
                f'@font-face {{ font-family: "NotoSansSC-Local"; '
                f'src: url(data:font/ttf;base64,{b64}) format("truetype"); '
                f'font-weight: {w}; font-style: normal; }}')
    else:
        vf = os.path.join(FONTS_DIR, "NotoSansSC-VF.ttf")
        if os.path.isfile(vf) and os.path.getsize(vf) > 1_000_000:
            with open(vf, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("ascii")
            faces.append(
                f'@font-face {{ font-family: "NotoSansSC-Local"; '
                f'src: url(data:font/ttf;base64,{b64}) format("truetype"); '
                f'font-weight: 100 900; font-style: normal; }}')
        else:
            return "", len(static)
    return "\n".join(faces), len(static)


def inject_html(html_path, css, out_html):
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()
    block = f"<style>\n{css}\n</style>\n"
    if "</head>" in html:
        html = html.replace("</head>", block + "</head>", 1)
    elif "</HEAD>" in html:
        html = html.replace("</HEAD>", block + "</HEAD>", 1)
    else:
        html = block + html
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html)
    return out_html


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=300, **kw)


def main():
    args = sys.argv[1:]
    out = None
    allow_low_fill = False
    keep_render_html = False
    positional = []
    it = iter(args)
    for a in it:
        if a in ("--output", "-o"):
            out = next(it, None)
        elif a == "--allow-low-fill":
            allow_low_fill = True
        elif a == "--keep-render-html":
            keep_render_html = True
        elif a in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            positional.append(a)
    if not positional:
        print(__doc__)
        return 1
    src = os.path.abspath(positional[0])
    if not os.path.isfile(src):
        print(f"[make_pdf] input not found: {src}")
        return 1
    out = os.path.abspath(out or os.path.splitext(src)[0] + ".pdf")
    os.makedirs(os.path.dirname(out), exist_ok=True)

    # 0) HTML pre-flight QA
    html_qa_cmd = [sys.executable, os.path.join(SCRIPTS, "check_html.py"), src]
    if allow_low_fill:
        html_qa_cmd.append("--allow-placeholders")
    hq = run(html_qa_cmd)
    if hq.stdout.strip():
        print(hq.stdout.strip())
    if hq.returncode != 0:
        if hq.stderr.strip():
            print(hq.stderr.strip())
        return hq.returncode

    exp_r = run([sys.executable, os.path.join(SCRIPTS, "check_html.py"), src,
                 "--print-expected-pages"])
    expected_pages = exp_r.stdout.strip() if exp_r.returncode == 0 and exp_r.stdout.strip().isdigit() else None

    # 1) fonts
    css, n_static = build_font_css()
    if css:
        print(f"[make_pdf] embedding {n_static if n_static == 3 else 'variable'} "
              f"Noto Sans SC font(s) as base64 @font-face")
    else:
        print("[make_pdf] WARN: bundled fonts missing in assets/fonts/ — relying on "
              "system fonts. Run: python3 scripts/setup_env.py (network needed once).")

    # 2) render inside a temp dir so a failed run never leaks a 41 MB .render.html
    with tempfile.TemporaryDirectory(prefix="hr_render_") as td:
        if css:
            render_path = (os.path.splitext(out)[0] + ".render.html" if keep_render_html
                           else os.path.join(td, "booklet.render.html"))
            src_render = inject_html(src, css, render_path)
            if keep_render_html:
                print(f"[make_pdf] keeping injected HTML at {src_render}")
        else:
            src_render = src

        rendered = False
        node = shutil.which("node")
        if node:
            r = run([node, os.path.join(SCRIPTS, "render_pdf.js"), src_render,
                     "--output", out])
            if r.returncode == 0 and os.path.isfile(out) and os.path.getsize(out) > 0:
                print(r.stdout.strip())
                rendered = True
            else:
                print(f"[make_pdf] playwright path failed ({r.returncode}): "
                      f"{(r.stderr or r.stdout).strip()[:300]}")
        else:
            print("[make_pdf] node not found — using browser fallback renderer")
        if not rendered:
            r = run([sys.executable, os.path.join(SCRIPTS, "render_browser.py"),
                     src_render, out])
            print(r.stdout.strip())
            if not (r.returncode == 0 and os.path.isfile(out) and os.path.getsize(out) > 0):
                print(f"[make_pdf] RENDER FAILED.\n{r.stderr.strip()[:500]}")
                return 1

    # 3) QA gate
    qa_cmd = [sys.executable, os.path.join(SCRIPTS, "check_pdf.py"), out]
    if allow_low_fill:
        qa_cmd.append("--allow-low-fill")
    if expected_pages:
        qa_cmd.extend(["--expected-pages", expected_pages])
    r = run(qa_cmd)
    print(r.stdout.strip())
    if r.returncode == 2:
        print("[make_pdf] QA ran in degraded mode (install pymupdf or pypdf+pdftoppm for full checks)")
        return 0
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
