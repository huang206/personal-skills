# grounded-investigation

面向技术调研与 Debug 排错的通用防幻觉技能，纯 Markdown 零运行时依赖，不绑定特定代码仓库、Agent Harness 或运行环境。

技能面向 LLM 的正文（`SKILL.md` 与 `references/`）使用英文，本说明面向人，使用中文。

## 核心能力与四条铁律

本技能不靠“请严谨、不要编造”这类口号，而是用四条硬门禁降低偷懒与幻觉：

1. **真值层级优先：** `当次实测输出 > 本轮实读文件/日志 > 本轮获取的一手官方文档/源码 > 二手资料 > 训练记忆（记忆永远不得单独作为依据）`。未实际读到的路径、行号、API、版本号一律禁止编造。
2. **四态证据分栏：** 关键论断强制标注 `[observed]`、`[reproduced]`、`[inferred]`、`[unknown]`，将观测事实与推理、未查证项物理隔离。
3. **无根因禁修 + 2 次前提熔断：** Debug 模式下未取得报错证据和复现前严禁改代码；列出 2 到 4 个可证伪假设并单变量验证；共享同一前提连续失败 2 次必须停手直接检验该前提；失败 3 次停手升级汇报。
4. **交付前鲜活验证：** 最终修改后必须重新执行原始复现命令与相关测试并核查完整输出，清理全部 `[DEBUG-<tag>]` 临时探针，禁用无证据的 `should work` / `probably fixed` 等措辞。

## 目录结构

```text
grounded-investigation/
├── SKILL.md                               # 四条铁律、双模式流程、自适应详略与环境降级规则
├── README.md                              # 本说明文档
└── references/
    └── checklists-and-templates.md        # 反合理化拦截表、禁用词清单、分级模板、熔断模板与反证子代理提示词
```

## 通用性与环境降级

- **仓库无关：** 不依赖特定语言、框架或目录结构；无 git 时自动跳过 diff/log/bisect。
- **Harness 无关：** 标准 `SKILL.md` 格式，不依赖私有 Hook 或 MCP；内置 `opencode`、`agy` 与通用 Agent 映射。
- **环境无关：** 无 shell 时退化为静态只读排查并将运行期验证标为 `[unknown]`；无网络时绝不用记忆冒充最新文档；无子代理时在主会话内执行反证检查。

## 与其他技能的分工

- `grounded-investigation`（本技能）：负责查清真相、代码机制、根因排错与交付前鲜活验证。
- `empirical-research`：对照项目的 `PRINCIPLES.md` 与 `GOALS.md` 评估“新需求/新方案该不该做”，输出 `adopt` / `adapt` / `reject` / `ask` 裁决笔记。
- `tech-writing`：事实核实完成后，负责正式 RFC / ADR / 故障复盘的成文与去 AI 味审校。
- `postgres-review` / `security-audit`：当调查范围收敛到 PostgreSQL 或安全漏洞时，切入对应的专项取证技能。

## 设计来源

本技能为原创 MIT 实现，综合了以下开源项目的有效机制（未照搬原文）：

- `obra/superpowers`（`systematic-debugging`、`verification-before-completion`）：无根因禁修铁律、反合理化拦截表、鲜活验证门禁与连续失败熔断。
- `ychampion/ystack`（`diagnosing-bugs`、`debug-loop`）：最小红灯复现环、带标签临时日志（`[DEBUG-<tag>]`）与可证伪假设排名。
- `alamops/skills`（`investigate`）：改前只读取证、调用点完整性检查与临时目录隔离验证。
- `asteasolutions/ai-toolkit`（`grounded-research`）：审计式证据分栏、置信度分级与可选独立反证复核。
- `cursor/plugins`（`pstack`）：`prove-it-works` 与 `attack-the-premise` 原则。

## 常见触发 Prompt

### Mode A：严谨调研与代码查证

- “用 `grounded-investigation` 核查一下这个仓库里认证 token 的真实校验流程，别猜，每条结论带上实读的 `file:line`。”
- “先做证据核查：当前锁定版本的依赖到底支不支持这个参数？区分实读事实、推理和未查证项。”

### Mode B：防幻觉 Debug

- “用 `grounded-investigation` 排查这个测试失败，先复现并找出根因，确认前不要直接改代码。”
- “刚才修两次都没好，别再猜了，按前提熔断重新检验我们的共同假设，修完用原命令重跑验证。”

## 安装

在 `personal-skills` 仓库根目录执行 `./install.sh`，即可软链到 `~/.agents/skills/grounded-investigation`，由 `opencode`、`agy`、Claude Code、Codex 与 ZCode 自动发现。
