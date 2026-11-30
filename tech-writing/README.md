# tech-writing

面向工程文档的写作与审校 Skill，以中文为主、兼顾英文。覆盖系统与架构设计（RFC / ADR）、技术调研与选型报告、故障复盘，以及 Diataxis 工程文档（Tutorial / How-to / Reference / Explanation / README）。

起草和去 AI 味审校分两遍执行。审校只改表达，不改事实；工程文档保持克制、中性、信息密度高，不做博客式的口语化改写。

## 目录结构

```text
tech-writing/
├── SKILL.md                     # 入口：双模式、技术内容保护红线、9 条核心规则、风格锚点
├── README.md                    # 本说明文档
├── references/                  # 按需读取，避免首轮占用过多上下文
│   ├── doc-blueprints.md        # 文档分类矩阵与结构模板（RFC / ADR / 调研报告 / 故障复盘 / Diataxis）
│   ├── style-zh-en.md           # 中文写作与混排规范、英文简明表达、双语术语策略
│   └── de-ai-review.md          # Pass 2 审校清单、质量门禁、diff 审校模板
└── scripts/
    └── lint.py                  # Pass 2 机械检查（仅依赖 Python 3 标准库）
```

## 设计原则与来源

1. **先定文档类型再动笔：** 分类方法参考 `github/awesome-copilot` 中的 `documentation-writer`（Diataxis）。写作前锁定单一文档类型，教程、参数表和设计取舍分开写。
2. **句法与排版：** 整合 `ruanyf/document-style-guide` 的短句、去空洞动词、中英文混排规则，以及 `obra/the-elements-of-style` / `softaworks/agent-toolkit` 的结论前置（BLUF）与主动语态原则。
3. **两遍分离的去 AI 味审校：** 模式清单与评分门禁参考 `op7418/Humanizer-zh`、`blader/humanizer` 和 `hardikpandya/stop-slop`。其中“增加人味、口语化”的要求已去掉。长文档的审校交给独立子代理执行（运行环境支持时），避免起草和审校在同一上下文里互相干扰。
4. **技术内容保护红线：** 不改代码块、命令参数、配置键名、报错原文、版本号和实测数据；不改变确定度；审校只删改、不新增事实。缺失信息标 `[待补充: ...]`，Agent 自己提出的备选方案或风险标 `[待确认]`，交付时列出全部缺口。
5. **可核对的门禁：** `scripts/lint.py` 机械检查禁用词、超长句、中英文空格、标点宽度、标题跳级和 emoji，并列出全部占位符。模型自评只负责脚本覆盖不到的维度。

## 常见用法

### Mode A：从零起草或重构文档

先执行 Pass 1 起草，再执行 Pass 2 审校。篇幅较长的设计文档、调研报告和故障复盘会先给出大纲，确认后再写正文。

- “用 `tech-writing` 写一份缓存降级与熔断的系统设计文档，包含非目标、备选方案对比和故障模式。”
- “基于这组压测笔记整理一份技术选型调研报告，区分实测事实与官方文档声明。”
- “根据这份告警记录和聊天记录写一份故障复盘。”

### Mode B：审校已有草稿

直接进入 Pass 2，保留原文结构和技术主张。

- “用 `tech-writing` 对这篇架构设计做一遍去 AI 味审校，删掉空话和嵌套长句，保留所有指标和限定条件。”
- “只输出审校修改表，不要重写全文。”

### 单独运行检查脚本

```bash
python3 ~/.agents/skills/tech-writing/scripts/lint.py docs/design.md
python3 ~/.agents/skills/tech-writing/scripts/lint.py docs/design.md --strict   # 警告也视为失败
```

`error` 必须修复；`warning` 需要结合上下文判断（例如真正的技术对比“瓶颈不是 CPU，而是磁盘 IO”会触发警告，但应保留）。需要豁免的段落可用 `<!-- lint-ignore-start -->` 和 `<!-- lint-ignore-end -->` 包围。

## 安装

规则为纯 Markdown；检查脚本只依赖 Python 3 标准库。以下两种方式选一种，同时使用会出现两个同名 Skill。

### 方式一：同步到 `~/.agents/skills/`（ZCode / Claude Code / Codex，以及能发现该目录的 agy）

```bash
rsync -av --delete ~/work/personal-skills/tech-writing/ ~/.agents/skills/tech-writing/
```

Windows PowerShell：

```powershell
Copy-Item -Recurse -Force $env:USERPROFILE\work\personal-skills\tech-writing $env:USERPROFILE\.agents\skills\
```

### 方式二：软链接到 agy 全局目录

仅当你的 agy 不读取 `~/.agents/skills/` 时使用（可先确认该目录下已有的 Skill 是否出现在 agy 的可用列表中）：

```bash
ln -s ~/work/personal-skills/tech-writing ~/.gemini/config/skills/tech-writing
```

### CherryStudio 等不支持 SKILL.md 的工具

1. 把 [SKILL.md](SKILL.md) 和 `references/` 下的三个文件加入自定义助手的知识库，或把 `SKILL.md` 内容粘贴到系统提示词中，并注明 `references/` 的路径。
2. 长文档分两轮对话执行：第一轮起草结构和内容，第二轮要求按 `references/de-ai-review.md` 只改表达、不改事实。
