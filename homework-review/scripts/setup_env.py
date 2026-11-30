#!/usr/bin/env python3
"""setup_env.py — cross-platform first-use setup for homework-review.

Windows / macOS / Ubuntu / container environments. Checks and prepares:
  1. Fonts: verifies Noto Sans SC 400/700/900 TTFs (or VF fallback) in
     <skill>/assets/fonts/ (downloads only if missing).
  2. Python deps: pillow, pillow-heif, pymupdf (or pypdf+pdftoppm QA fallback).
  3. Renderer: Node+playwright (incl. @playwright/mcp) OR a Chromium browser
     (Chrome/Edge/Chromium or /opt/playwright, /opt/puppeteer headless shell).
Prints per-OS install hints. Safe to re-run. Exit 0 always (informational).

Run:  python3 scripts/setup_env.py     (Windows: python / py)
"""
import os
import shutil
import subprocess
import sys
import urllib.request

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(SKILL_DIR, "scripts")
FONTS_DIR = os.path.join(SKILL_DIR, "assets", "fonts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from render_browser import find_browser  # noqa: E402

FONT_URLS = {
    # Static TTF instances (TrueType outlines — required; CFF/OTF "Noto Sans CJK"
    # variants embed badly in some pipelines). Verified Google Fonts direct links.
    400: "https://fonts.gstatic.com/s/notosanssc/v40/k3kCo84MPvpLmixcA63oeAL7Iqp5IZJF9bmaG9_FnYw.ttf",
    700: "https://fonts.gstatic.com/s/notosanssc/v40/k3kCo84MPvpLmixcA63oeAL7Iqp5IZJF9bmaGzjCnYw.ttf",
    900: "https://fonts.gstatic.com/s/notosanssc/v40/k3kCo84MPvpLmixcA63oeAL7Iqp5IZJF9bmaG3bCnYw.ttf",
}
FONT_FALLBACK = ("https://github.com/google/fonts/raw/main/ofl/notosanssc/"
                 "NotoSansSC%5Bwght%5D.ttf")

PY_HINTS = {
    "win32": "py -m pip install pillow pillow-heif pymupdf",
    "darwin": "python3 -m pip install pillow pillow-heif pymupdf",
    "linux": "python3 -m pip install pillow pillow-heif pymupdf  # or in PEP 668 container: uv pip install --system --break-system-packages pillow-heif pymupdf",
}
BROWSER_HINTS = {
    "win32": "Nothing to do — Edge ships with Windows 10/11 (or: winget install Google.Chrome)",
    "darwin": "brew install --cask google-chrome   (or install Edge/Chrome from the web)",
    "linux": "sudo apt install chromium-browser   # or google-chrome-stable / microsoft-edge",
}


def ok(msg):
    print(f"  [OK]   {msg}")


def warn(msg):
    print(f"  [WARN] {msg}")


def download_font(weight, dest):
    url = FONT_URLS[weight]
    try:
        urllib.request.urlretrieve(url, dest)
    except Exception:
        raise IOError(f"static weight {weight} URL failed")
    with open(dest, "rb") as f:
        if f.read(4) != b"\x00\x01\x00\x00":
            raise IOError("not a TTF (bad magic bytes)")


def download_variable_font():
    """One-time fallback: the variable TTF covers weights 100–900."""
    dest = os.path.join(FONTS_DIR, "NotoSansSC-VF.ttf")
    urllib.request.urlretrieve(FONT_FALLBACK, dest)
    with open(dest, "rb") as f:
        if f.read(4) != b"\x00\x01\x00\x00":
            os.remove(dest)
            raise IOError("variable font download failed validation")


def setup_fonts():
    print("== Fonts (Noto Sans SC -> assets/fonts/, no OS install) ==")
    os.makedirs(FONTS_DIR, exist_ok=True)
    missing = [w for w in FONT_URLS
               if not (os.path.exists(path := os.path.join(FONTS_DIR, f"NotoSansSC-{w}.ttf"))
                       and os.path.getsize(path) > 1_000_000)]
    vf = os.path.join(FONTS_DIR, "NotoSansSC-VF.ttf")
    have_vf = os.path.isfile(vf) and os.path.getsize(vf) > 1_000_000
    if not missing or have_vf:
        ok("fonts present in assets/fonts/" + (" (variable fallback)" if missing and have_vf else ""))
        return
    print(f"  downloading weights {missing} (needs network, once)...")
    failed = []
    for w in missing:
        dest = os.path.join(FONTS_DIR, f"NotoSansSC-{w}.ttf")
        try:
            download_font(w, dest)
            ok(f"NotoSansSC-{w}.ttf downloaded")
        except Exception as e:
            failed.append(w)
            if os.path.isfile(dest):
                os.remove(dest)
            warn(f"NotoSansSC-{w}.ttf: {e}")
    if failed:
        try:
            download_variable_font()
            ok("variable font NotoSansSC-VF.ttf downloaded (covers all weights)")
            failed = []
        except Exception as e:
            warn(f"variable font fallback failed: {e}")
    if failed:
        warn(f"manual fallback: download static TTFs from "
             f"https://fonts.google.com/noto/specimen/Noto+Sans+SC into {FONTS_DIR}")


def check_python_deps():
    print("== Python dependencies ==")
    hint = PY_HINTS.get(sys.platform, PY_HINTS["linux"])
    for mod, pip_name in (("PIL", "pillow"), ("pillow_heif", "pillow-heif")):
        try:
            __import__(mod)
            ok(f"{pip_name} available")
        except ImportError:
            warn(f"{pip_name} missing — {hint}")

    has_pymupdf = False
    for mod in ("pymupdf", "fitz"):
        try:
            __import__(mod)
            has_pymupdf = True
            break
        except ImportError:
            pass
    if has_pymupdf:
        ok("pymupdf available (primary QA backend)")
    else:
        has_pypdf = False
        try:
            __import__("pypdf")
            has_pypdf = True
        except ImportError:
            pass
        if has_pypdf and shutil.which("pdftoppm"):
            ok("pypdf + pdftoppm available (full QA fallback; pymupdf optional)")
        else:
            warn(f"pymupdf missing (and pypdf+pdftoppm incomplete) — {hint}  (QA degrades gracefully)")


def has_playwright_node():
    node = shutil.which("node")
    if not node:
        return False
    probe = (
        "const fs=require('fs'),path=require('path'),{execSync}=require('child_process');"
        "function has(p){try{require.resolve(p);return true}catch(e){return false}}"
        "if(has('playwright'))process.exit(0);"
        "if(process.env.PLAYWRIGHT_PATH&&has(process.env.PLAYWRIGHT_PATH))process.exit(0);"
        "try{const r=execSync('npm root -g',{encoding:'utf8'}).trim();"
        "for(const s of ['playwright',path.join('@playwright','mcp','node_modules','playwright')])"
        "if(fs.existsSync(path.join(r,s)))process.exit(0);}catch(e){}"
        "if(process.env.NODE_PATH){for(const d of process.env.NODE_PATH.split(path.delimiter))"
        "for(const s of ['playwright',path.join('@playwright','mcp','node_modules','playwright')])"
        "if(fs.existsSync(path.join(d,s)))process.exit(0);}"
        "process.exit(1);"
    )
    try:
        subprocess.run([node, "-e", probe], check=True, capture_output=True, timeout=30)
        return True
    except Exception:
        return False


def check_renderer():
    print("== Renderer (need ONE of: Node+playwright, or a Chromium browser) ==")
    node = shutil.which("node")
    pw_ok = has_playwright_node()
    if pw_ok:
        ok("Node.js + playwright resolvable")
    else:
        hint = ("npm i -g playwright && npx playwright install chromium"
                if node else "install Node.js, or rely on a system browser below")
        warn(f"playwright not available — {hint}")

    browser = find_browser()
    if browser:
        ok(f"browser binary: {browser}" + (" (fallback ready)" if pw_ok else " (renderer ready)"))
    elif pw_ok:
        warn("no external browser binary — playwright's bundled chromium will be used if installed "
             "(run: npx playwright install chromium)")
    else:
        warn("NO RENDERER: install playwright (above) or a browser — "
             f"{BROWSER_HINTS.get(sys.platform, BROWSER_HINTS['linux'])}")


def main():
    print(f"homework-review setup — {sys.platform}")
    setup_fonts()
    check_python_deps()
    check_renderer()
    print("\nSetup check complete. Re-run anytime; all steps are idempotent.")


if __name__ == "__main__":
    main()
