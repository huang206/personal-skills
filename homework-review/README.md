# homework-review

Give it photos of a child's graded homework or test → get a polished, kid-friendly
PDF: error analysis, knowledge-point explanations with worked examples for every
wrong question (plus variants and ★ challenge items), similar practice problems, a
Chinese parent summary page, and an answer key on the separate last page.

Every session also accumulates a **learning-profile memory file** (knowledge points
and weak areas) — see "Memory file" below. Memory records only: it never changes
booklet content unless you explicitly ask for review/history.

Field-tested end-to-end on 4th-grade Go Math (rounding, place value, multiplication)
and Wonders Language Arts (conjunctions/commas) worksheets.

**Cross-platform: Windows, macOS, and Linux (Ubuntu).** All tooling is Python
(prebuilt wheels everywhere) + either Node/playwright or any system Chromium
browser — on Windows that means Edge, which ships with the OS.

## What's inside

```
homework-review/
├── SKILL.md                 # 6-phase workflow (the entry point for any LLM)
├── README.md                # this file
├── references/
│   ├── image-analysis.md    # two-pass transcription + anti-hallucination prompts
│   ├── figures.md           # redraw source figures (arrays/jump lines/models) as inline SVG
│   ├── content-design.md    # error grouping, metaphors, Fix anatomy, practice rules
│   ├── memory-protocol.md   # learning-profile memory: format, read/write rules
│   └── layout-rules.md      # pagination, fill targets, QA loop
├── assets/
│   ├── template.html        # full CSS + page skeleton + subject add-ons
│   └── fonts/               # Noto Sans SC 400/700/900 TTFs (committed; re-downloaded by setup_env.py if stripped)
├── tests/
│   └── selftest.py          # one-command install verification (any platform)
└── scripts/                 # all cross-platform (Windows: python/py; mac/linux: python3)
    ├── setup_env.py         # fonts + dependency/browser checks + per-OS hints
    ├── convert_images.py    # HEIC/JPG/PNG → normalized JPG (EXIF-aware, collision-safe)
    ├── crop_image.py        # full-resolution region cropper for Pass 3 inspection
    ├── make_pdf.py          # ONE command: embed fonts (temp copy) → render → QA
    ├── render_pdf.js        # Playwright renderer (incl. @playwright/mcp & /opt/playwright)
    ├── render_browser.py    # system Chrome/Edge/Chromium & headless-shell fallback
    └── check_pdf.py         # PDF QA gate (pymupdf or pypdf+pdftoppm fallback)
```

## Install — OpenCode, Antigravity (agy), ZCode/Claude Code, CherryStudio

### OpenCode + Antigravity (Paseo Docker)

Run `./install.sh --prune-dupes` from the `personal-skills` repo root to symlink
`homework-review` (alongside all other portable skills) into `~/.agents/skills/` —
discovered natively by both `opencode` and `agy` without duplicating the 31 MB fonts
or creating duplicate entries in `~/.config/opencode/skills/` or `~/.gemini/config/skills/`.

Notes for Paseo Docker:
- Ensure `pillow-heif` and `pymupdf` are installed in the image (`uv pip install --system --break-system-packages pillow-heif pymupdf`). Playwright and `chrome-headless-shell` from `playwright-mcp` (`/opt/playwright`) and `pypdf` + `pdftoppm` QA fallback are auto-detected out of the box.
- Set `HR_ARCHIVE_DIR` if you want PDFs archived under a workspace-shared path (e.g. `/workspace/homework-archive`) instead of `~/homework-review`. If sending photos via Telegram, upload them **as files** (uncompressed original resolution).

### ZCode / Claude Code / generic harnesses

| Platform | Install |
|---|---|
| All | Copy or symlink into `~/.agents/skills/homework-review/` (or project `.zcode/skills/`). |

On Windows, `tar -xf homework-review.zip -C "%USERPROFILE%\.agents\skills\"`
(Windows 10 1803+ ships `tar`, which reads zip) or use Explorer.

### CherryStudio (no native SKILL.md support)

1. **Agent/system prompt**: paste `SKILL.md` + the three `references/*.md` into a
   custom agent's system prompt, keeping the skill folder path so the model can
   call scripts and read the template; or
2. **Knowledge base**: add this folder as a knowledge source and instruct the
   agent: "When the user sends graded homework photos, follow
   homework-review/SKILL.md."

Works the same on Windows/macOS/Linux — the model only needs to emit the commands;
the scripts run locally.

## Runtime requirements (per platform)

Common core (all platforms): **Python 3.9+** and `pip install pillow pillow-heif pymupdf`
(prebuilt wheels for Windows/macOS/Linux; pymupdf optional — QA degrades without it).

| Need | Windows | macOS | Ubuntu |
|---|---|---|---|
| Python | `winget install Python.Python.3.12` (or python.org) | `brew install python` | preinstalled |
| pip deps | `py -m pip install pillow pillow-heif pymupdf` | `python3 -m pip install …` | `python3 -m pip install …` |
| Renderer | **nothing** — Edge ships with Windows 10/11 | browser usually present; else `brew install --cask google-chrome` | `sudo apt install chromium-browser` |
| Optional Node path | `winget install OpenJS.NodeJS` then `npm i -g playwright && npx playwright install chromium` | same via brew-installed node | same |

Fonts: none installed at OS level. Static Noto Sans SC (400/700/900, ~31 MB) TTFs
are bundled in `assets/fonts/` (and re-downloaded once by `setup_env.py` if omitted
in a slim copy), and `make_pdf.py` embeds them into each PDF build as base64
`@font-face` — the verified workaround for Chromium's `file://` font CORS block,
making output identical on every OS.

Self-test after install (Windows: `python`/`py`; macOS/Linux: `python3`):

```bash
python3 scripts/setup_env.py       # first use: fonts + deps + browser check
python3 tests/selftest.py          # verify: deps, fonts, renderer, full build + QA gate
```

## Memory & archive

- Location: `~/.homework-review/memory.md` (override with `HR_MEMORY`; for
  multiple children use `~/.homework-review/<child>/memory.md`). Survives
  skill upgrades; back it up by copying that file.
- After every booklet: session log entry + mastery table update
  (knowledge point / status new→improving→mastered / miss count / error pattern).
- **Privacy of content**: memory accumulates silently. Booklets are built from the
  CURRENT homework only — no review items, no trend notes, unless you explicitly
  ask ("加历史回顾", "复习之前的", "make a review sheet").

## Archive (delivered booklets)

Every generated PDF (with its editable HTML source and optional report `.md`) is
archived via `scripts/archive_deliverable.py` into
`$HR_ARCHIVE_DIR/<subject>/<YYYY-MM-DD>/` (default
`~/homework-review/<subject>/<YYYY-MM-DD>/`), with an auto-maintained
`INDEX.md` catalog at the archive root. Scratch files and intermediate build scripts
stay strictly in `/tmp` and never enter the archive. Together with
`~/.homework-review/memory.md`, this forms the child's complete learning record.

## Key hard-won behaviors encoded in this skill

1. **Anti-hallucination transcription**: vision models silently auto-correct
   children's wrong answers (read 202 as 232). The mandatory second pass with the
   character-by-character prompt is what actually finds the errors.
2. **No vision arithmetic**: every answer in the booklet is re-computed in Python.
3. **Font-embedding gate**: CJK in a simple-font (WinAnsi) PDF renders as garbage
   in Adobe/WPS while looking fine in lenient viewers — `check_pdf.py` fails the
   build if it detects this.
4. **Fill-ratio gate**: spill pages and overstuffed sections are caught by
   per-page pixel analysis, with a defined rebalancing loop.
5. **Answer key always the last page**; parent summary (Chinese) just before it.
6. **Memory records, never intervenes** — accumulation without unrequested
   personalization.
7. **Figures follow the source** — pictured problems (arrays, jump number lines,
   area models, comparison bars) are redrawn as inline SVG in their Fix and in
   fresh-number practice analogs; drawn counts are Python-verified like arithmetic
   (`references/figures.md`).
8. **Local-first image ingestion + subagent inspection** — non-JPG/PNG photos (HEIC…)
   convert to JPG locally via the bundled Pillow+pillow-heif normalizer (optional
   `heif-convert` fallback) into a temp session `work/` folder outside git repos.
   When delegating Pass 2 or visual QA to a subagent, pass absolute paths to the
   normalized/cropped JPGs with the anti-hallucination templates embedded.

## License notes

- Skill code/docs: use freely (MIT-style).
- Noto Sans SC fonts: SIL Open Font License 1.1 — static 400/700/900 TTFs are
  bundled in `assets/fonts/` for offline use (re-downloaded on demand from Google
  Fonts by `setup_env.py` if omitted in a slim distribution).
