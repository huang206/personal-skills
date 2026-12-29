# empirical-research

对新需求、架构选型或工具引入做实证验证：先对照 `docs/PRINCIPLES.md` 与 `docs/GOALS.md` 核查，动手前预登记阈值，运行成本最低且最可能证伪它的检查，强制做一次反向挑战，最后将唯一裁决（`adopt` / `adapt` / `reject` / `ask`）与证据落盘到 `docs/research/YYYY-MM-DD-<slug>.md`。

技能面向 LLM 的正文（`SKILL.md` 与 `references/`）使用英文，本说明面向人，使用中文。

## 目录结构

```text
empirical-research/
├── SKILL.md                           # 6 步流程、权限边界与 opencode / agy 映射
├── README.md                          # 本说明文档
├── references/
│   └── research-note-template.md      # 研究笔记模板、6 级证伪阶梯与预算分级表
├── scripts/
│   └── check_research.py              # 零依赖 Python 3 裁决、证据标签与占位符校验
└── tests/
    └── selftest.py                    # 正反例 fixture 自检脚本
```

## 设计来源

本技能为原创 MIT 实现，思路受 Lauren Tan（`@poteto`）提出的三元技能框架启发（`https://x.com/poteto/status/2137630422595231887`），并综合了以下社区实现的关键机制（未照搬原文）：

- 预登记通过/否决线、证据三态标签（`[measured]` / `[read]` / `[inferred]`）与可复现落盘（参考 `ychampion/ystack`）。
- 6 级最低成本证伪阶梯与按可逆性分级预算（参考 `frankchu91/elemental-agent-skills`）。
- 强制反向挑战初步裁决、逐条原则/目标影响评估、以及裁决不附带实现/改策略权限（参考 `DannyMac180/skills`）。

## 与其他技能的分工

- `design-principles` 与 `project-goals`：提供长期权衡规则和可测目标；本技能只消费它们，不擅自修改它们。
- `postgres-review` / `security-audit`：评估数据库或安全相关命题时，用于专项取证。
- `tech-writing`：本技能产出紧凑的决策备忘录；需要面向外部利益相关者的正式 RFC、ADR 或长篇调研报告时，再交给 `tech-writing` 组织与去 AI 味审校。

## 常见用法

- “用 `empirical-research` 评估一下这个项目要不要加 AST 解析缓存，先查原则和目标，再用最低成本验证。”
- “对比方案 A 和方案 B 在当前仓库的实测开销，把结论落盘到 `docs/research/`。”

## 独立校验与自检

```bash
python3 empirical-research/scripts/check_research.py <note-or-project-root>
python3 empirical-research/scripts/check_research.py <note-or-project-root> --strict
python3 empirical-research/tests/selftest.py
```

退出码：`0` 通过，`1` 存在错误（或 `--strict` 模式下存在警告），`2` 路径不存在或未找到笔记文件。

## 安装

在 `personal-skills` 仓库根目录执行 `./install.sh`，即可软链到 `~/.agents/skills/empirical-research`，由 `opencode`、`agy`、Claude Code、Codex 与 ZCode 自动发现。
