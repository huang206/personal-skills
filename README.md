# personal-skills

本仓库提供跨 Agent Harness 的可移植个人技能（`SKILL.md` 格式）。各技能统一软链至 `~/.agents/skills/` 目录。软链后由 `opencode`、Antigravity（`agy`）、Claude Code、ZCode 和 Codex 自动发现与复用。

与特定工具强耦合的扩展保留在各自配置仓库，不纳入本仓库。依赖专属子代理权限或自定义斜杠命令编排的 `/commit`、`/critic`、`/issue` 不在其中。`managing-google-workspace` 已从 `opencode-config` 迁入并完成 `opencode` / `agy` 双端适配。

## 环境要求

| 组件 | 依赖 | 适用环境 |
| :--- | :--- | :--- |
| 安装脚本（`install.sh`） | Bash | Linux、macOS、WSL 与 Paseo Docker |
| 统一校验脚本（`scripts/validate_skills.py`） | Python 3（仅标准库） | 跨平台 |
| 单个技能运行环境 | 按需安装 | 见对应 `README.md` 或 `SKILL.md` |

未使用 WSL 的 Windows 环境无需运行 `install.sh`。

## 快速开始

### 安装技能软链

在仓库根目录执行 `./install.sh`，将仓库内全部含 `<skill>/SKILL.md` 的目录软链到 `~/.agents/skills/`：

```bash
./install.sh                # 软链全部技能到 ~/.agents/skills/
./install.sh --prune-dupes  # 同时清理 ~/.config/opencode/skills 与 ~/.gemini/config/skills 中的同名重复软链
./install.sh --target DIR   # 指定目标目录（也可用 TARGET_DIR 环境变量覆盖）
./install.sh --dry-run      # 仅预览计划操作，不改动文件系统
./install.sh --unlink       # 移除目标目录中指向本仓库的软链
```

目标路径若已有其他文件、目录或指向他处的软链，脚本会先备份为 `<dst>.bak.<YYYYMMDDHHMMSS>` 再创建软链。

未使用 WSL 的 Windows 环境可在 PowerShell 中将目标技能目录复制到 `%USERPROFILE%\.agents\skills\`。

### 校验结构与规范

运行统一校验脚本，确认所有技能符合可移植格式：

```bash
python3 scripts/validate_skills.py
```

脚本按技能目录检查以下 5 项内容：

1. YAML frontmatter 合法性：`name` 为小写连字符格式且与目录名一致，`description` 非空。
2. 路径可移植性：`SKILL.md` 正文不含宿主机绝对路径（允许沙箱路径 `/home/agent`）。
3. 本地链接有效性：`SKILL.md` 正文中的相对路径链接在磁盘上存在。
4. 脚本语法正确性：仓库内全部 `.py` 文件可通过 `py_compile` 编译。
5. 符号与纯文本约束：`homework-review` 禁用彩色 emoji，`tech-writing` 及 4 个工程决策与调查技能（`design-principles`、`project-goals`、`empirical-research`、`grounded-investigation`）禁用 emoji 与装饰符号。

## 目录结构

```text
personal-skills/
├── install.sh                   # 幂等安装、备份、去重与卸载脚本
├── scripts/
│   └── validate_skills.py       # 仅依赖 Python 3 标准库的统一校验脚本
├── CHANGELOG.md                 # 版本变更记录
├── LICENSE                      # MIT 许可证
└── <skill-name>/                # 单个技能目录
    ├── SKILL.md                 # 技能入口与 YAML frontmatter
    ├── README.md                # 可选，面向人的说明文档
    ├── references/              # 可选，按需读取的参考资料
    ├── scripts/                 # 可选，辅助脚本
    ├── assets/                  # 可选，静态模板与字体资源
    └── tests/                   # 可选，自检脚本
```

## 技能目录（共 33 个）

### 自研技能（3 个）

| 技能 | 说明 | 文档入口 |
| :--- | :--- | :--- |
| `homework-review` | 解析已批改作业与试卷错题，并生成巩固 PDF。支持双遍转录、Python 算术验算、SVG 图形重绘、离线 Noto Sans SC 字体内嵌与版面 QA。学情档案位于 `~/.homework-review/memory.md`（`HR_MEMORY`）；归档输出位于 `~/homework-review/`（`HR_ARCHIVE_DIR`）。 | [README](homework-review/README.md) / [SKILL](homework-review/SKILL.md) |
| `skillhub` | 仅当用户在 prompt 中明确要求使用 `skillhub` 时启用，规范通过本地 `skillhub` CLI 搜索、安全审查（平台报告 + 隔离暂存验签 + 本地代码审计）、安装、升级与校验技能。 | [SKILL](skillhub/SKILL.md) |
| `tech-writing` | 工程文档起草与去 AI 味审校，以中文为主、兼顾英文。覆盖 RFC / ADR、调研报告、故障复盘与 Diataxis 文档。采用两遍分离流程，附仅依赖 Python 3 标准库的 `scripts/lint.py`。 | [README](tech-writing/README.md) / [SKILL](tech-writing/SKILL.md) |

### 工程决策与元技能（4 个）

| 技能 | 说明 | 文档入口 |
| :--- | :--- | :--- |
| `design-principles` | 建立、应用、盲测校准并修订项目长期权衡原则，默认维护 `docs/PRINCIPLES.md`（根目录已有时就地复用）。附防泄题盲测模板、零依赖 `scripts/check_principles.py` 与 `tests/selftest.py`。 | [README](design-principles/README.md) / [SKILL](design-principles/SKILL.md) |
| `project-goals` | 定义、复测并评估项目整体与子系统成功指标，默认维护 `docs/GOALS.md`（根目录已有时就地复用）。强制指标、可执行命令、带日期基线、目标与护栏，附 `scripts/check_goals.py` 与 `tests/selftest.py`。 | [README](project-goals/README.md) / [SKILL](project-goals/SKILL.md) |
| `empirical-research` | 按预登记阈值与 6 级最低成本证伪阶梯评估新需求或方案，强制反向挑战并将唯一裁决（`adopt` / `adapt` / `reject` / `ask`）与证据落盘至 `docs/research/YYYY-MM-DD-<slug>.md`。附 `scripts/check_research.py` 与 `tests/selftest.py`。 | [README](empirical-research/README.md) / [SKILL](empirical-research/SKILL.md) |
| `grounded-investigation` | 通用防幻觉调研与 Debug 排错技能（纯 Markdown 零依赖，仓库/Harness/环境无关）。强制真值层级、四态证据分栏、无根因禁修与 2 次前提熔断、自适应 Light/Standard 简报及交付前鲜活验证。 | [README](grounded-investigation/README.md) / [SKILL](grounded-investigation/SKILL.md) |

### 调研、资讯与翻译（4 个）

| 技能 | 说明 | 文档入口 |
| :--- | :--- | :--- |
| `tianji-business-search` | 来源 SkillHub（`tianji-business-search`）。免费企业商查技能，涵盖工商、股东、司法风险、融资上市与舆情尽调，已适配跨平台检索，强制来源/日期标注、高风险交叉核验与结论前置。 | [SKILL](tianji-business-search/SKILL.md) |
| `daily-finance` | 来源 SkillHub（`@clawhub_foxxc/daily-finance`）。每日财经热榜与投资资讯聚合，仅报实抓条目并保留来源/时间，失败如实说明不脑补，纯文本结论前置。 | [SKILL](daily-finance/SKILL.md) |
| `rss-summarizer` | 来源 SkillHub（`@clawhub_wanan9812/rss-summarizer`）。RSS/Atom 订阅源管理、抓取过滤与摘要，已适配 Pi 沙箱将订阅数据持久化至 `~/pi/rss-summarizer/`。 | [SKILL](rss-summarizer/SKILL.md) |
| `baoyu-translate` | 来源 SkillHub（`@clawhub_jimliu/baoyu-translate`）。三模式（quick/normal/refined）中英长文精翻与术语表工作流，支持默认直通、长文首块小样预览与独立只读审校。 | [SKILL](baoyu-translate/SKILL.md) |

### 办公文档（4 个）

| 技能 | 说明 | 文档入口 |
| :--- | :--- | :--- |
| `docx` | Word 文档（`.docx` / `.dotx`）创建、读取、编辑、批注与修订。 | [SKILL](docx/SKILL.md) |
| `pptx` | PowerPoint 演示文稿（`.pptx` / `.potx`）生成、拆分、编辑与缩略图检查。 | [SKILL](pptx/SKILL.md) |
| `xlsx` | 电子表格（`.xlsx` / `.xlsm` / `.xltx` / `.csv` / `.tsv`）公式计算、数据清洗与图表编辑。 | [SKILL](xlsx/SKILL.md) |
| `pdf` | PDF 合并、拆分、表单填写、文本与表格提取及扫描件 OCR，已适配中文 `rapidocr_onnxruntime` 路径。 | [SKILL](pdf/SKILL.md) |

### 图表与网页演示（2 个）

| 技能 | 说明 | 文档入口 |
| :--- | :--- | :--- |
| `design-doc-mermaid` | 从源码或设计文本生成 Mermaid 图表与架构设计文档（实读锚定、纯文本默认、校验后嵌入），含图表提取与转图脚本。 | [README](design-doc-mermaid/README.md) / [SKILL](design-doc-mermaid/SKILL.md) |
| `guizang-ppt-skill` | 生成横向翻页单文件 HTML 网页 PPT，提供电子杂志与瑞士国际主义两套主题及演讲者模式；支持 80/20 关键澄清与 3 页小样预览门禁。 | [README](guizang-ppt-skill/README.md) / [SKILL](guizang-ppt-skill/SKILL.md) |

### Docker 与沙箱（12 个）

| 技能 | 说明 | 文档入口 |
| :--- | :--- | :--- |
| `docker-docs` | 查询最新官方 Docker 文档并附来源链接。优先调用 `search_docker_docs` MCP，不可用时回退至 `docs.docker.com/llms.txt`。 | [SKILL](docker-docs/SKILL.md) |
| `docker-project-foundations` | 项目容器化初始化，涵盖 `Dockerfile`、`compose.yaml` 与 `.dockerignore` 编写。 | [SKILL](docker-project-foundations/SKILL.md) |
| `docker-build-strategies` | 优化与加固 `Dockerfile`，涵盖多阶段构建、层缓存、非 root 用户与镜像瘦身。 | [SKILL](docker-build-strategies/SKILL.md) |
| `docker-compose-patterns` | 编写与调试 Docker Compose v2 配置，涵盖健康检查、依赖顺序、卷、网络与开发环境覆盖。 | [SKILL](docker-compose-patterns/SKILL.md) |
| `docker-destructive-guardrails` | Docker 破坏性命令安全护栏，执行删除或清理前明确说明影响范围并获取确认。 | [SKILL](docker-destructive-guardrails/SKILL.md) |
| `docker-agent-config` | 编写 Docker Agent（`cagent`）的 `agent.yaml` 配置，涵盖模型、工具集与多代理团队。 | [SKILL](docker-agent-config/SKILL.md) |
| `docker-agent-run` | 使用 `docker agent run` 运行代理，涵盖安全模式、`--sandbox` 隔离、`--worktree` 与故障排查。 | [SKILL](docker-agent-run/SKILL.md) |
| `docker-agent-deploy` | 将 Docker Agent 暴露为 MCP / HTTP / A2A / ACP 服务。支持通过 OCI 仓库分发，或运行 `docker agent eval` 评测。 | [SKILL](docker-agent-deploy/SKILL.md) |
| `docker-sandboxes-lifecycle` | 使用独立 `sbx` CLI 管理微虚拟机沙箱的创建、运行、重连、文件复制、端口与清理。 | [SKILL](docker-sandboxes-lifecycle/SKILL.md) |
| `docker-sandboxes-env` | 编写并运行声明式 `sbxenv.yaml` 沙箱环境配置与宿主机生命周期命令。 | [SKILL](docker-sandboxes-env/SKILL.md) |
| `docker-sandboxes-kits` | 编写、组合与发布 Docker Sandboxes v3 Kit（`workload` / `mixin`），配合 `kit-tck` 校验。 | [SKILL](docker-sandboxes-kits/SKILL.md) |
| `docker-sandboxes-network-credentials` | 通过 `sbx policy` 与 `sbx secret` 配置沙箱出站网络策略与凭据注入。 | [SKILL](docker-sandboxes-network-credentials/SKILL.md) |

### 云工具与 Workspace（2 个）

| 技能 | 说明 | 文档入口 |
| :--- | :--- | :--- |
| `gcloud` | Google Cloud CLI（`gcloud`）命令语法校验、操作安全护栏、输出精简与属性归因约定。 | [SKILL](gcloud/SKILL.md) |
| `managing-google-workspace` | Google Workspace（Drive、Docs、Sheets、Slides、Gmail、Calendar 等 12 项服务）MCP 工具路由与参数参考，适配 `opencode` 与 `agy`（配合 `workspace-mcp` 使用）。 | [SKILL](managing-google-workspace/SKILL.md) |

### 数据库（1 个）

| 技能 | 说明 | 文档入口 |
| :--- | :--- | :--- |
| `postgres-review` | 评审 PostgreSQL 数据库设计是否遵循最佳实践、定位慢查询与冗余索引并给出带证据的修复。覆盖 8 步评审流程、只读诊断脚本（D01-D20）、设计检查表、库探查与迁移安全参考，附仅依赖 `psql` 的自检。蒸馏自 `timescale/pg-aiguide`（Apache-2.0）与 `supabase/agent-skills`（MIT）。 | [README](postgres-review/README.md) / [SKILL](postgres-review/SKILL.md) |

### 安全审计（1 个）

| 技能 | 说明 | 文档入口 |
| :--- | :--- | :--- |
| `security-audit` | 来源 `cloudflare/security-audit-skill`（MIT）。代码库、API、服务与 CLI 的安全指导及六阶段漏洞审计工作流（侦察、覆盖率账本猎杀、独立对抗验证、结构化校验、复核与目标中立报告），内置零依赖 Node.js 校验器（`validate-coverage-ledger.cjs`、`validate-findings.cjs`）。 | [SKILL](security-audit/SKILL.md) |

## 新增技能约定

1. 标准目录布局：技能入口为 `<skill-name>/SKILL.md`，frontmatter 的 `name` 须与目录名一致。大体积参考置于 `references/`，辅助脚本置于 `scripts/`，静态模板置于 `assets/`，自检置于 `tests/selftest.py`。
2. 命令写法便于前缀放行：在 `SKILL.md` 中用 `<skill-dir>/scripts/...` 代替未定义的 `$SKILL_DIR`。避免多行内联 `python3 - <<'EOF'`，方便 `opencode` 与 `agy` 按命令前缀授权。
3. 兼容双端动作描述：涉及读文件、看图或派发子代理时，同时说明 `opencode`（`read`、`task`）与 `agy`（`read_file`、`invoke_subagent`）。跨工具传递路径时统一使用绝对文件路径。
4. 脚本由主代理执行：在无 user namespaces 的容器中，`agy` 只读子代理沙箱无法执行 Shell。构建、裁剪与渲染脚本统一由主代理运行。
5. 临时产物写入 `/tmp/`：会话中间文件存放于 `/tmp/opencode/`、`/tmp/agy/` 或 `$TMPDIR`。勿将临时文件写入代码仓库，避免误触发 `opencode` 的 `review-gate`。
6. 路径与纯文本约束：`SKILL.md` 不硬编码宿主机用户名路径。面向人的文档使用中文，面向 LLM 的技能文件保持英文。自研技能与文档禁用 emoji。

## 变更记录与许可证

- 变更历史见 [CHANGELOG.md](CHANGELOG.md)。
- 仓库根目录代码与文档采用 MIT License，详见 [LICENSE](LICENSE)。自研的 `design-principles`、`project-goals`、`empirical-research`、`grounded-investigation` 同属根目录 MIT License，思路分别受 `@poteto` 及社区实现（`ychampion/ystack`、`frankchu91/elemental-agent-skills`、`DannyMac180/skills`、`aaronshaf/skills`、`obra/superpowers`、`alamops/skills`、`asteasolutions/ai-toolkit`、`cursor/plugins`）启发，正文为独立原创编写。
- 引入的第三方技能与内嵌资源沿用各自声明的许可证：
  - `docx`、`pptx`、`xlsx`、`pdf`、`gcloud` 及 12 个 `docker-*` 技能：Apache-2.0
  - `guizang-ppt-skill`：AGPL-3.0
  - `design-doc-mermaid`：MIT
  - `security-audit`：MIT（Copyright (c) 2025-2026 Cloudflare, Inc.，来源 `cloudflare/security-audit-skill`，见 [security-audit/LICENSE](security-audit/LICENSE)）
  - `postgres-review`：MIT（Copyright (c) 2026 safulas，含改编自 `supabase/agent-skills` 的 MIT 内容）；其中 `references/design-checklist.md`、`references/migration-safety.md`、`references/exploration.md` 因含改编自 `timescale/pg-aiguide` 的内容采用 Apache-2.0，见 [postgres-review/NOTICE](postgres-review/NOTICE)、[LICENSE](postgres-review/LICENSE) 与 [LICENSE.apache-2.0](postgres-review/LICENSE.apache-2.0)）
  - `homework-review/assets/fonts/` 中的 Noto Sans SC 字体：SIL Open Font License 1.1
