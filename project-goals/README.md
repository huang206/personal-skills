# project-goals

定义、复测并评估项目整体与各子系统的成功指标，维护单一权威文件（默认 `docs/GOALS.md`；若项目根目录已有 `GOALS.md` 则就地复用）。每个活跃目标强制包含指标、可执行命令、带日期的基线、目标值与防退化护栏。

技能面向 LLM 的正文（`SKILL.md` 与 `references/`）使用英文，本说明面向人，使用中文。

## 目录结构

```text
project-goals/
├── SKILL.md                           # 定义、复测、变更评审三模式与 opencode / agy 映射
├── README.md                          # 本说明文档
├── references/
│   └── template-and-rubric.md         # GOALS.md 模板、指标质量表与灵敏度测试清单
├── scripts/
│   └── check_goals.py                 # 零依赖 Python 3 四要素与过期基线校验脚本
└── tests/
    └── selftest.py                    # 正反例 fixture 自检脚本
```

## 设计来源

本技能为原创 MIT 实现，思路受 Lauren Tan（`@poteto`）提出的三元技能框架启发（`https://x.com/poteto/status/2137630422595231887`），并综合了以下社区实现的关键机制（未照搬原文）：

- 复测模式（Re-measure）、`History` 波动区间与临时副本灵敏度校验（确认指标真的能被破坏触发）（参考 `ychampion/ystack`）。
- 指标 / 基线 / 目标 / 护栏四要素、子系统向上溯源（`Serves:`）、`Met Goals` 显式归档与 90 天基线过期告警（参考 `frankchu91/elemental-agent-skills`）。

## 常见用法

### Mode A：首次定义目标与指标

- “用 `project-goals` 为这个项目定义整体和关键子系统的 `docs/GOALS.md`，现场跑一遍当前基线。”

### Mode B：一键复测（`GOALS.md` 已存在时默认进入）

- “用 `project-goals` 复测 `docs/GOALS.md`，汇报哪些指标超出了平时波动区间、是否有护栏退化。”

### Mode C：变更前后对照评审

- “按 `docs/GOALS.md` 说明这次改动服务哪个 `G<n>`，改动后重跑命令贴出前后数值和护栏结果。”

## 独立校验与自检

```bash
python3 project-goals/scripts/check_goals.py <project-root>
python3 project-goals/scripts/check_goals.py <project-root> --strict --max-age-days 90
python3 project-goals/tests/selftest.py
```

退出码：`0` 通过，`1` 存在错误（或 `--strict` 模式下存在警告），`2` 目标文件不存在或参数非法。

## 安装

在 `personal-skills` 仓库根目录执行 `./install.sh`，即可软链到 `~/.agents/skills/project-goals`，由 `opencode`、`agy`、Claude Code、Codex 与 ZCode 自动发现。
