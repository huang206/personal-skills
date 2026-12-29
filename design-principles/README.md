# design-principles

为项目建立、应用、盲测校准并修订长期权衡原则，维护单一权威文件（默认 `docs/PRINCIPLES.md`；若项目根目录已有 `PRINCIPLES.md` 则就地复用）。

技能面向 LLM 的正文（`SKILL.md` 与 `references/`）使用英文，本说明面向人，使用中文。

## 目录结构

```text
design-principles/
├── SKILL.md                           # 四种工作模式、自治边界与 opencode / agy 映射
├── README.md                          # 本说明文档
├── references/
│   └── template-and-rubric.md         # PRINCIPLES.md 模板、反模式表与盲测子代理提示词
├── scripts/
│   └── check_principles.py            # 零依赖 Python 3 结构校验脚本
└── tests/
    └── selftest.py                    # 正反例 fixture 自检脚本
```

## 设计来源

本技能为原创 MIT 实现，思路受 Lauren Tan（`@poteto`）提出的三元技能框架启发（`https://x.com/poteto/status/2137630422595231887`），并综合了以下社区实现的关键机制（未照搬原文）：

- 历史决策留出集与独立上下文盲测校准（eval），以及 `Agents may decide alone` / `Ask first` / `Proposed` 分区（参考 `ychampion/ystack`）。
- 盲测防泄题剥离：发送给隔离校准子代理的副本先移除 `Seen in:` 引用与具体示例（参考 `aaronshaf/skills`）。
- 零依赖 Python 机械校验：编号唯一、必填字段、占位符、权衡句式与空话告警（参考 `frankchu91/elemental-agent-skills`）。

## 常见用法

### Mode A：从零起草或挖掘原则

- “用 `design-principles` 扫描最近 git 提交和 ADR，帮我起草这个项目的 `docs/PRINCIPLES.md`。”
- 新项目提交历史不足时，会通过 3 到 5 轮二选一权衡访谈起草候选条目；无人确认时全部放入 `## Proposed` 并标记 `Draft, not agreed yet`。

### Mode B：在决策中应用原则

- “结合 `docs/PRINCIPLES.md`，判断这次缓存方案应该选方案 A 还是方案 B，并点名依据的 `P<n>`。”

### Mode C：独立盲测校准（eval）

- “用 `design-principles` 留出 5 个历史决策，给干净子代理盲测当前 `docs/PRINCIPLES.md` 的命中率，再告诉我哪些类别可以放进 `Agents may decide alone`。”

### Mode D：人类审批修订

- “刚才我推翻了你的选择，帮我判断是特例还是需要修订 `P<n>`，修订后按变更日志记录。”

## 独立校验与自检

```bash
python3 design-principles/scripts/check_principles.py <project-root>
python3 design-principles/scripts/check_principles.py <project-root> --strict
python3 design-principles/tests/selftest.py
```

退出码：`0` 通过，`1` 存在错误（或 `--strict` 模式下存在警告），`2` 目标文件不存在。

## 安装

在 `personal-skills` 仓库根目录执行 `./install.sh`，即可软链到 `~/.agents/skills/design-principles`，由 `opencode`、`agy`、Claude Code、Codex 与 ZCode 自动发现。
