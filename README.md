# personal-skills
Personal Skills for LLM Harness

Personal LLM skill collection, version-controlled. Each folder is a self-contained
skill following the open SKILL.md convention (works with ZCode, Claude Code, and
as pasted instructions in CherryStudio).

## Skills

### homework-review

Graded homework/test photos → kid-friendly PDF (error analysis, knowledge-point
explanations, practice problems, Chinese parent page, answer key on the last page),
plus a persistent learning-profile memory file that accumulates knowledge points
and weak areas across sessions (records only — never changes booklet content
unless explicitly asked).

- Platform support: Windows / macOS / Ubuntu / Paseo Docker (Python core; Node+playwright
  or Chromium/Edge/headless-shell for rendering; works with `opencode`, `agy`, ZCode,
  Claude Code)
- Docs: see `homework-review/README.md`

**Install (use from harnesses):** copy or sync into the cross-tool skill
directory — the installed copy is what harnesses discover:

```bash
rsync -av --delete --exclude '.git' ~/work/personal-skills/homework-review/ ~/.agents/skills/homework-review/
# Windows (PowerShell): Copy-Item -Recurse -Force $env:USERPROFILE\work\personal-skills\homework-review $env:USERPROFILE\.agents\skills\
```

**Note on fonts:** `assets/fonts/*.ttf` (~31 MB, Noto Sans SC, SIL OFL 1.1) are
committed for offline use. A slim clone without them still works —
`python3 scripts/setup_env.py` re-downloads them once.

**Learning-profile memory & archive** live OUTSIDE this repo at
`~/.homework-review/memory.md` (override with `$HR_MEMORY`; multi-child:
`~/.homework-review/<child>/memory.md`) and `~/homework-review/` (override with
`$HR_ARCHIVE_DIR`). Back them up separately if desired.

### tech-writing

面向技术文档、系统与架构设计（RFC / ADR）、技术调研报告和故障复盘的起草与去 AI 味
审校 Skill，以中文为主兼顾英文。起草（Pass 1）和只改表达、不改事实的审校（Pass 2）
分两遍执行，保持克制、中性、信息密度高的工程语体。规则为纯 Markdown，附带的检查脚本
`scripts/lint.py` 只依赖 Python 3 标准库。

- 文档说明：参见 `tech-writing/README.md`

**安装（两种方式选一种，同时使用会出现两个同名 Skill）：**

```bash
# 方式一：同步到跨工具目录（agy 能发现该目录时也用这种方式）
rsync -av --delete ~/work/personal-skills/tech-writing/ ~/.agents/skills/tech-writing/
# 方式二：仅当 agy 不读取 ~/.agents/skills/ 时，软链接到 agy 全局目录
ln -s ~/work/personal-skills/tech-writing ~/.gemini/config/skills/tech-writing
```
