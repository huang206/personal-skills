# personal-skills

跨 Agent Harness 的可移植个人技能仓库（Portable `SKILL.md` 格式），统一通过 `~/.agents/skills/` 被 `opencode`、Antigravity（`agy`）、Claude Code、ZCode 和 Codex 自动发现与复用。

特定工具强耦合的扩展（例如依赖专属子代理权限或自定义斜杠命令编排的 `/commit`、`/critic`、`/issue`、以及依赖 `opencode` `workspace-mcp` 权限策略的 `managing-google-workspace`）保留在各自配置仓库，不放入本仓库。

## 安装与校验

### 一键软链到 `~/.agents/skills/`（Linux / macOS / Paseo Docker）

```bash
./install.sh                # 将仓库内所有技能软链到 ~/.agents/skills/
./install.sh --prune-dupes  # 同时清理 ~/.config/opencode/skills 与 ~/.gemini/config/skills 中的同名重复软链
./install.sh --dry-run      # 仅预览，不改动文件系统
./install.sh --unlink       # 卸载指向本仓库的软链
```

Windows PowerShell（若未使用 WSL）：将目标技能目录复制到 `%USERPROFILE%\.agents\skills\`。

### 统一结构与规范校验

```bash
python3 scripts/validate_skills.py
```

自动检查每个 `<skill>/SKILL.md` 的 YAML frontmatter（`name` 与目录名一致、`description` 非空）、相对链接有效性与 Python 脚本语法。

## 技能目录（共 21 个）

### 自研技能

- **`homework-review`**：拍照批改后的作业/试卷解析与错题巩固 PDF 生成（反幻觉双遍转录、Python 算术验算、SVG 图形重绘、离线 Noto Sans SC 字体内嵌、`pymupdf` / `pypdf+pdftoppm` 版面 QA 与跨会话学情档案）。支持 Windows / macOS / Ubuntu / Paseo Docker（`opencode`、`agy`、ZCode、Claude Code）。详情见 `homework-review/README.md`；持久化学习档案与归档输出位于 `~/.homework-review/memory.md`（`$HR_MEMORY`）与 `~/homework-review/`（`$HR_ARCHIVE_DIR`）。
- **`tech-writing`**：面向技术文档、系统与架构设计（RFC / ADR）、技术调研报告与故障复盘的起草与去 AI 味审校（中文为主兼顾英文，Pass 1 结构起草 + Pass 2 锁事实审校，附带仅依赖 Python 3 标准库的 `scripts/lint.py`）。详情见 `tech-writing/README.md`。

### 办公文档（4 个）

- **`docx`**：Word 文档（`.docx` / `.dotx`）创建、读取、排版与批注/修订处理。
- **`pptx`**：PowerPoint 演示文稿（`.pptx` / `.potx`）生成、拆分与版面检查。
- **`xlsx`**：电子表格（`.xlsx` / `.xlsm` / `.csv` / `.tsv`）公式计算、清洗与图表生成。
- **`pdf`**：PDF 合并、拆分、表单填写、文本/表格提取及扫描件 OCR（已适配中文 `rapidocr` 路径）。

### 图表与网页演示（2 个）

- **`design-doc-mermaid`**：从源码或设计文本生成 Mermaid 图表与架构设计文档（`extract_mermaid.py` / `mermaid_to_image.py`）。
- **`guizang-ppt-skill`**：生成横向翻页单文件 HTML 网页 PPT（含电子杂志与瑞士国际主义两套主题及演讲者视图）。

### Docker 与沙箱（12 个）

- `docker-docs`、`docker-project-foundations`、`docker-build-strategies`、`docker-compose-patterns`
- `docker-agent-config`、`docker-agent-run`、`docker-agent-deploy`
- `docker-sandboxes-env`、`docker-sandboxes-kits`、`docker-sandboxes-lifecycle`、`docker-sandboxes-network-credentials`
- `docker-destructive-guardrails`

### 云工具（1 个）

- **`gcloud`**：Google Cloud CLI（`gcloud`）命令参考、操作规范与属性归因约定。

## Portable Skill 编写规范（新增技能约定）

1. **标准布局**：每个技能目录为 `<skill-name>/SKILL.md`（frontmatter `name` 必须与目录名完全一致），大体量参考放 `references/`，辅助脚本放 `scripts/`，静态模板放 `assets/`，自检放 `tests/selftest.py`。
2. **禁止未定义环境变量与内联 heredoc**：在 `SKILL.md` 中用字面占位 `<skill-dir>/scripts/...` 代替 `$SKILL_DIR`，避免复杂多行 `python3 - <<'EOF'`，方便 `opencode` 与 `agy` 按命令前缀放行。
3. **双端动作描述**：涉及读文件/看图或派发子代理时同时兼容 `opencode`（`read`、`task`）与 `agy`（`read_file`、`invoke_subagent`），并要求传递**绝对文件路径**。
4. **脚本只放主代理执行**：在无 user namespaces 的容器中，`agy` 只读子代理沙箱无法执行 Shell；构建、裁剪与渲染脚本统一在主代理运行。
5. **临时产物进 `/tmp/`**：会话中间文件放到 `/tmp/opencode/` 或 `/tmp/agy/`（或 `$TMPDIR`），不要写进当前代码仓库，避免误触发 `opencode` 的 `review-gate`。
6. **无机器绝对路径与无滥用 emoji**：`SKILL.md` 不硬编码宿主机用户名路径；自研技能禁用彩色 emoji。
