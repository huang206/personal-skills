#!/usr/bin/env python3
"""Mechanical Pass-2 checks for the tech-writing skill (Python 3 standard library only).

Usage:
    python3 lint.py FILE.md [FILE.md ...] [--strict] [--max-zh 40] [--max-en 35]

Errors (exit code 1): emoji, high-confidence AI phrases, missing space between
Chinese and Latin text or inline code, half-width punctuation after Chinese,
malformed ellipsis, skipped heading levels.
Warnings (exit code 0 unless --strict): context-dependent phrases, long
sentences, stacked transition openers, inconsistent number spacing.
Placeholders ([待补充: ...], [待确认], [待验证: ...], [TBD: ...], [To confirm])
are listed so the delivery note can report gaps.

Skipped regions: YAML front matter, fenced code blocks, inline code, link URLs,
HTML comments, and anything between <!-- lint-ignore-start --> and
<!-- lint-ignore-end -->.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CJK = "[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]"
CJK_RE = re.compile(CJK)

EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]")
PLACEHOLDER_RE = re.compile(r"\[(?:待补充|待确认|待验证|TBD|To confirm)[^\]]*\]")
INLINE_CODE_RE = re.compile(r"(`+)(.+?)\1")
LINK_RE = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
URL_RE = re.compile(r"https?://\S+")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
HEADING_RE = re.compile(r"^(#{1,6})\s+\S")
BLOCK_START_RE = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+|>)")
MARKER_RE = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+|>\s*)")

ZH_ERROR = [
    "赋能", "抓手", "颠覆性", "里程碑式", "划时代", "无缝", "极致体验", "全方位",
    "全链路打通", "值得注意的是", "需要指出的是", "需要说明的是", "不可否认", "显而易见",
    "众所周知", "从某种意义上说", "归根结底", "综上所述", "总而言之", "不言而喻",
    "毋庸置疑", "本文将", "接下来我们将", "让我们", "深入探讨", "织锦", "画卷",
    "充满活力", "未来可期", "挑战与展望", "奠定了坚实基础", "希望以上内容",
    "如有其他问题", "业界普遍认为",
]
ZH_WARN = [
    "闭环", "开箱即用", "至关重要", "不可或缺", "显著提升", "极大地", "进行", "做出",
    "开展", "助力", "基石", "双刃剑", "重塑", "格局", "宝贵的",
]
ZH_WARN_PATTERNS = [
    (re.compile(r"不是[^。！？；\n]{1,30}?[，,]\s*而是"),
     "binary contrast; keep only if it corrects a real technical misreading"),
    (re.compile(r"不仅[^。！？；\n]{1,40}?而且"), "不仅……而且……; state both facts directly"),
    (re.compile(r"与其说[^。！？；\n]{1,30}?不如说"), "rhetorical contrast"),
    (re.compile(r"从而[^。！？；\n]{0,12}?(?:提升|提高|优化|保障|增强|实现)"),
     "trailing summary tail; keep only a specific, verifiable consequence"),
]
EN_ERROR = [
    ("delve", r"delv(?:e|es|ed|ing)"), ("tapestry", "tapestry"), ("testament to", "testament to"),
    ("beacon", "beacon"), ("paradigm shift", "paradigm shift"), ("seamless", r"seamless(?:ly)?"),
    ("effortless", r"effortless(?:ly)?"), ("holistic", "holistic"), ("game-changer", r"game[- ]changer"),
    ("leverage", r"leverag(?:e|es|ed|ing)"), ("here's the thing", "here's the thing"),
    ("let's dive in", "let's dive in"), ("let's unpack", "let's unpack"),
    ("it's worth noting", r"it(?:'s| is) worth noting"), ("let that sink in", "let that sink in"),
    ("at its core", "at its core"), ("the key takeaway", "the key takeaway"),
]
EN_WARN = [
    ("landscape", "landscape"), ("navigate", r"navigat(?:e|es|ed|ing)"),
    ("crucial", r"crucial(?:ly)?"), ("pivotal", "pivotal"), ("robust", "robust"),
    ("underscore", r"underscor(?:e|es|ed|ing)"), ("foster", r"foster(?:s|ed|ing)?"),
    ("importantly", "importantly"), ("utilize", r"utiliz(?:e|es|ed|ing)"),
    ("in order to", "in order to"), ("due to the fact that", "due to the fact that"),
]
EN_ERROR_RES = [(label, re.compile(rf"\b{p}\b", re.I)) for label, p in EN_ERROR]
EN_WARN_RES = [(label, re.compile(rf"\b{p}\b", re.I)) for label, p in EN_WARN]
EN_WARN_PATTERNS = [
    (re.compile(r"\b(?:it's|this is|that's) not (?:just |only |merely )?[^.;!?]{1,60}[;,]\s*(?:it's|but)\b",
                re.I), "binary 'not X, it's Y' frame"),
    (re.compile(r",\s*(?:ensuring|highlighting|underscoring|showcasing|reflecting)\b", re.I),
     "trailing -ing summary clause"),
]
TRANSITIONS = ("此外", "然而", "同时", "与此同时", "不仅如此", "另一方面", "另外",
               "Additionally", "Moreover", "Furthermore", "However")

SPACING_RE = re.compile(f"{CJK}[A-Za-z]|[A-Za-z]{CJK}")
HALF_PUNCT_RE = re.compile(f"{CJK}[,;:?!]")
ELLIPSIS_RE = re.compile(f"{CJK}\\.{{2,}}|。{{2,}}")
NUM_UNIT_RE = re.compile(f"{CJK}\\s?\\d+(?:\\.\\d+)?\\s?[A-Za-z]")
NUM_TIGHT_RE = re.compile(f"(?<![A-Za-z.\\d])\\d+{CJK}")
NUM_SPACED_RE = re.compile(f"(?<![A-Za-z.\\d])\\d+ {CJK}")
TOKEN_RE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.\-/+]*|\x00")
SENT_SPLIT_RE = re.compile(r"[。！？；!?;]|(?<=[A-Za-z0-9)\]])\.(?=\s|$)")


def preview(s: str, n: int = 24) -> str:
    s = s.replace("\x00", "`…`").strip()
    return s if len(s) <= n else s[:n] + "…"


def lint_file(path: Path, max_zh: int, max_en: int):
    findings = []  # (line, level, rule, message)
    placeholders = []
    lines = path.read_text(encoding="utf-8").splitlines()

    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() in ("---", "..."):
                start = i + 1
                break

    blocks = []  # [line, text, kind]
    cur = None
    tight, spaced = [], []
    in_fence = ignore = False
    prev_heading = 0

    def add(lineno, level, rule, msg):
        findings.append((lineno, level, rule, msg))

    for idx in range(start, len(lines)):
        lineno = idx + 1
        raw = lines[idx]
        if "<!-- lint-ignore-start -->" in raw:
            ignore = True
            if cur:
                blocks.append(cur)
            cur = None
            continue
        if "<!-- lint-ignore-end -->" in raw:
            ignore = False
            continue
        if ignore:
            continue
        if FENCE_RE.match(raw):
            in_fence = not in_fence
            if cur:
                blocks.append(cur)
            cur = None
            continue
        if in_fence:
            continue

        line = HTML_COMMENT_RE.sub("", raw).replace("\u2019", "'")

        for m in EMOJI_RE.finditer(line):
            add(lineno, "error", "emoji", f"U+{ord(m.group()):04X}")

        hm = HEADING_RE.match(line)
        if hm:
            lvl = len(hm.group(1))
            if prev_heading and lvl > prev_heading + 1:
                add(lineno, "error", "heading-skip", f"H{prev_heading} -> H{lvl}")
            prev_heading = lvl

        for m in INLINE_CODE_RE.finditer(line):
            before = line[m.start() - 1] if m.start() > 0 else ""
            after = line[m.end()] if m.end() < len(line) else ""
            if before and CJK_RE.match(before):
                add(lineno, "error", "spacing", f"add a space before inline code: {preview(line[max(0, m.start() - 4):m.end()])}")
            if after and CJK_RE.match(after):
                add(lineno, "error", "spacing", f"add a space after inline code: {preview(line[m.start():m.end() + 4])}")

        prose = INLINE_CODE_RE.sub("\x00", line)
        for m in PLACEHOLDER_RE.finditer(prose):
            placeholders.append((lineno, m.group()))
        prose = PLACEHOLDER_RE.sub("\x00", prose)
        prose = LINK_RE.sub(r"\1", prose)
        prose = URL_RE.sub("\x00", prose)
        prose = prose.replace("*", "")

        for term in ZH_ERROR:
            if term in prose:
                add(lineno, "error", "ai-phrase", term)
        for term in ZH_WARN:
            if term in prose:
                add(lineno, "warning", "ai-phrase", f"{term} (check context)")
        for rx, msg in ZH_WARN_PATTERNS:
            if rx.search(prose):
                add(lineno, "warning", "structure", msg)
        for term, rx in EN_ERROR_RES:
            if rx.search(prose):
                add(lineno, "error", "ai-phrase", term)
        for term, rx in EN_WARN_RES:
            if rx.search(prose):
                add(lineno, "warning", "ai-phrase", f"{term} (cut unless it has a concrete referent)")
        for rx, msg in EN_WARN_PATTERNS:
            if rx.search(prose):
                add(lineno, "warning", "structure", msg)

        for m in SPACING_RE.finditer(prose):
            add(lineno, "error", "spacing", f"add a space between Chinese and Latin: '{m.group()}'")
        for m in HALF_PUNCT_RE.finditer(prose):
            add(lineno, "error", "punctuation", f"use full-width punctuation after Chinese: '{m.group()}'")
        for m in ELLIPSIS_RE.finditer(prose):
            add(lineno, "error", "punctuation", f"use '……' for ellipsis: '{m.group()}'")
        for m in NUM_UNIT_RE.finditer(prose):
            if not re.match(f"{CJK} \\d+(?:\\.\\d+)? [A-Za-z]", m.group()):
                add(lineno, "warning", "number-spacing", f"use '中文 50 ms' spacing: '{m.group()}'")
        if NUM_TIGHT_RE.search(prose):
            tight.append(lineno)
        if NUM_SPACED_RE.search(prose):
            spaced.append(lineno)

        content = prose.strip()
        if not content:
            if cur:
                blocks.append(cur)
            cur = None
            continue
        if hm or content.startswith("|"):
            if cur:
                blocks.append(cur)
            cur = None
            blocks.append([lineno, content.lstrip("#").strip(), "heading" if hm else "table"])
            continue
        if cur is None or BLOCK_START_RE.match(line):
            if cur:
                blocks.append(cur)
            cur = [lineno, MARKER_RE.sub("", prose).strip(), "text"]
        else:
            joiner = "" if (CJK_RE.search(cur[1][-1:]) or cur[1][-1:] in "，。：；、（）") and CJK_RE.match(content) else " "
            cur[1] += joiner + content
    if cur:
        blocks.append(cur)

    if tight and spaced:
        minority = tight if len(tight) <= len(spaced) else spaced
        add(minority[0], "warning", "number-spacing",
            f"mixed '3个' / '3 个' styles (tight lines {tight[:5]}, spaced lines {spaced[:5]}); pick one")

    prev_transition = False
    for lineno, text, kind in blocks:
        if kind == "text":
            starts = text.startswith(TRANSITIONS)
            if starts and prev_transition:
                add(lineno, "warning", "transition", "consecutive blocks open with a transition word")
            prev_transition = starts
        else:
            prev_transition = False
        if kind == "heading":
            continue
        for cell in text.split("|"):
            for sent in SENT_SPLIT_RE.split(cell):
                s = sent.strip()
                if not s:
                    continue
                if CJK_RE.search(s):
                    units = len(CJK_RE.findall(s)) + len(TOKEN_RE.findall(s))
                    if units > max_zh:
                        add(lineno, "warning", "long-sentence", f"{units} units > {max_zh}: {preview(s)}")
                else:
                    words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))
                    if words > max_en:
                        add(lineno, "warning", "long-sentence", f"{words} words > {max_en}: {preview(s)}")

    findings.sort(key=lambda f: f[0])
    return findings, placeholders


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="tech-writing Pass-2 lint")
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--strict", action="store_true", help="fail on warnings too")
    ap.add_argument("--max-zh", type=int, default=40, help="max Chinese sentence units")
    ap.add_argument("--max-en", type=int, default=35, help="max English sentence words")
    args = ap.parse_args()

    total_err = total_warn = 0
    for path in args.files:
        if not path.is_file():
            print(f"{path}: file not found", file=sys.stderr)
            return 2
        findings, placeholders = lint_file(path, args.max_zh, args.max_en)
        for lineno, level, rule, msg in findings:
            print(f"{path}:{lineno}: {level}: [{rule}] {msg}")
        errs = sum(1 for f in findings if f[1] == "error")
        warns = len(findings) - errs
        total_err += errs
        total_warn += warns
        if placeholders:
            print(f"{path}: placeholders to report as gaps:")
            for lineno, ph in placeholders:
                print(f"  line {lineno}: {ph}")
        print(f"{path}: {errs} error(s), {warns} warning(s), {len(placeholders)} placeholder(s)")

    if total_err or (args.strict and total_warn):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
