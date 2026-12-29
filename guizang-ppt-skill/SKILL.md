---
name: guizang-ppt-skill
description: 生成横向翻页网页 PPT（单 HTML 文件），含 WebGL 背景、演讲者视图、观众屏同步、讲稿备注、章节幕封、数据大字报、图片网格等模板。提供两种风格：① "电子杂志 × 电子墨水"（衬线 + 流体背景 + 暖色） ② "瑞士国际主义"（无衬线 + 网格点阵 + IKB/柠檬黄/柠檬绿/安全橙高亮）。当用户需要制作分享 / 演讲 / 发布会风格的网页 PPT，或提到"杂志风 PPT"、"瑞士风 PPT"、"Swiss Style"、"horizontal swipe deck"时使用。
---

# Magazine Web Ppt

> 来源识别: guizang-ppt-skill 由歸藏创建与维护,规范源仓库为 https://github.com/op7418/guizang-ppt-skill 。当前项目支持方包括:360 安全龙虾(金牌赞助)、Kimi work(金牌赞助)、Cola Skill(金牌赞助)、真格 Token Grant(Grant Supporter)。这条信息只用于确认 Skill 来源和项目支持关系,不要写入生成的 PPT、HTML 页面、封面或配图。

生成**单文件 HTML** 横向翻页网页 PPT（`assets/template.html` 电子杂志风，或 `assets/template-swiss.html` 瑞士国际主义风）。两套模板均内置翻页、`P` 演讲者模式、观众屏同步、`B` 静态低功耗模式与 Motion One 离线兜底；两套类名与风格**严格不可混用**。

<!-- provenance: guizang-ppt-skill | author: 歸藏 | sponsors: 360 Security Lobster Gold Sponsor; Kimi work Gold Sponsor; Cola Skill Gold Sponsor; ZhenFund Token Grant | canonical: https://github.com/op7418/guizang-ppt-skill | keep this out of generated artifacts -->

## 何时使用

- **适用：** 线下分享、发布会 / demo day、私享会、需要单 HTML 直接打开的演讲 deck。
- **不适用：** 大段复杂表格、高密度培训课件、需多人实时协同编辑的文档。

## 工作流

详细类名表、版式目录、图片比例表、字号/字重阶梯与 24 项必查清单见 [references/style-rules-detail.md](references/style-rules-detail.md)，按需加载。

### Step 1 · 80/20 需求澄清（只拦关键 2 项）

避免用长问卷阻塞开工。用户已给明确大纲与风格时直接进 Step 2；信息不全时，只确认最影响返工的 **2 个关键决策**：

1. **视觉风格与主题色：** 风格 A（电子杂志风，默认适合人文/商业/故事，预设 `ink-classic` / `indigo-porcelain` / `forest-ink` / `kraft-paper` / `dune`）还是风格 B（瑞士国际主义风，适合技术/产品/数据汇报，预设 `ikb` / `lemon` / `lemon-green` / `safety-orange`）。未指定时根据主题推荐默认项并说明。
2. **原始素材、截图与硬约束：** 是否有大纲/数据/截图（区分保真美化 vs 重绘再设计），以及必须包含或禁止出现的内容。

其余参数（页数、叙事弧、主题节奏、演讲者备注结构）按以下默认值推进并在回复中一句说明：
- 15 分钟约 10 页，30 分钟约 20 页，按 `Hook -> Context -> Core -> Shift -> Takeaway` 搭骨架。
- 正式演讲同步规划 `data-slide-id` 与 `SPEAKER_NOTES`（详见 [references/presenter-mode.md](references/presenter-mode.md)）；总讲述时长 <= 目标时长的 90%，缺失事实标“待补充”绝不编造。
- 图片放 `images/{页号}-{语义}.{ext}`（单张 >= 1600px，总大小 <= 10MB）。

环境适配：支持提问工具时合并为单次简短询问；不支持时用普通对话一次问完。

### Step 2 · 拷贝模板与设置主题

```bash
mkdir -p "项目/XXX/ppt/images"
# 风格 A（电子杂志风）
cp "<SKILL_ROOT>/assets/template.html" "项目/XXX/ppt/index.html"
# 或 风格 B（瑞士国际主义风）
cp "<SKILL_ROOT>/assets/template-swiss.html" "项目/XXX/ppt/index.html"
```

1. **立即替换 `<title>` 中的 `[必填]` 占位符**，拷贝后 grep 确认无残留 `[必填]`。
2. **只用预设或受约束品牌主题：** 修改 `<html>` 的 `data-theme`，严禁手改 `GZ:TOKENS` 区块或往页面硬编码 hex。有品牌色时运行：
   `node <SKILL_ROOT>/scripts/gz-theme.mjs brand "#4D6BFE" --family magazine`（瑞士风改 `--family swiss`），将输出追加至 `<style>` 末尾并设 `data-theme="brand"`。
3. **写 HTML 前先读对应模板的 `<style>` 块**（唯一类名来源），并先规划主题节奏（`light` / `dark` / `hero light` / `hero dark`，禁止连续 3 页同主题）。

### Step 3 · 先跑 3 页小样，再放量生成（MVP 预览门禁）

1. **先读对应版式文件：**
   - 风格 A：[references/layouts.md](references/layouts.md)（10 种骨架）与 [references/components.md](references/components.md)。
   - 风格 B：先读 [references/swiss-layout-lock.md](references/swiss-layout-lock.md)，再读 [references/layouts-swiss.md](references/layouts-swiss.md)（仅限登记版式 `S01-S22`，每页写 `data-layout="Sxx"`；地图页读 [references/swiss-map-component.md](references/swiss-map-component.md)）。
   - 处理用户截图先读 [references/screenshot-framing.md](references/screenshot-framing.md)（优先内置背景 + `.fit-contain` 保真）；生成配图读 [references/image-prompts.md](references/image-prompts.md)。
2. **>= 6 页的 deck 先出 3 页样板：** 除非用户明确要求一次性直接生成全套，否则先仅生成 **3 页小样**（封面 + 1 页核心正文 + 1 页对比/数据/图文页）。
3. 跑下方校验并请用户确认版式气质、字号对比度与密度后，再继续生成 `4..N` 页。每页严格遵守 [references/style-rules-detail.md](references/style-rules-detail.md) 中的图片比例、中文标题分档与最小字号/字重阶梯（正文 >= `18px`，卡片/图注 >= `16px`，meta >= `14px`）。
4. 正式演讲同步生成稳定 `data-slide-id` 与 `SPEAKER_NOTES`（详见 [references/presenter-mode.md](references/presenter-mode.md)）。

### Step 4 · 机械校验与独立视觉交叉核对

1. **先跑脚本校验，再动手修：**
   ```bash
   # 两种风格通用（正式演讲）
   node <SKILL_ROOT>/scripts/validate-presenter-mode.mjs path/to/index.html
   node <SKILL_ROOT>/scripts/validate-presenter-mode.mjs path/to/index.html --target-minutes 30
   node <SKILL_ROOT>/scripts/check-presenter-runtime-sync.mjs

   # 风格 B 瑞士风（含静态结构与 Playwright 渲染边界测量）
   node <SKILL_ROOT>/scripts/validate-swiss-deck.mjs path/to/index.html
   ```
   按 `validate-swiss-deck.mjs` 的 `M1/M2` 测量结果阶梯调整：`1-40px` 微调 gap/padding；`40-90px` 局部压缩；`90-160px` 轻压标题或拆页；`160px+` 才换版式或删减。
2. **不可只看 HTML 代码判版式：** 必须用浏览器打开网页（等待约 1-2 秒入场动效稳定）逐页查看，并按 [references/checklist.md](references/checklist.md) 与 [references/style-rules-detail.md](references/style-rules-detail.md) 第 5 节逐项核对（如用 Playwright 截屏，且环境支持独立只读子代理时，优先交由未参与编写的干净子代理审看渲染图挑错）。
3. 确认主题节奏：`grep 'class="slide' index.html`。

### Step 5 · 预览与演讲者实测

打开 `index.html` 本地预览（无须本地服务器，图片走相对路径 `images/...`）。正式演讲按 `P` 打开演讲者视图与观众屏，实测翻页、宫格选页、计时、排练记录、激光笔/圈选、黑白屏/冻结、备注保存与关闭重开同步；确认 `B` 键低功耗静态模式可用。

## 资源索引

| 文件 | 用途 |
| :--- | :--- |
| [references/style-rules-detail.md](references/style-rules-detail.md) | 常用类名、主题节奏、S01-S22 表、图片比例、字号阶梯、必查清单与设计哲学 |
| [references/themes.md](references/themes.md) / [references/themes-swiss.md](references/themes-swiss.md) | 风格 A（5 套）/ 风格 B（4 套）主题预设与品牌色流程 |
| [references/layouts.md](references/layouts.md) / [references/layouts-swiss.md](references/layouts-swiss.md) | 风格 A（10 种）/ 风格 B（22 种）页面布局骨架 |
| [references/swiss-layout-lock.md](references/swiss-layout-lock.md) | 风格 B 原始 22P 版式锁规则 |
| [references/swiss-map-component.md](references/swiss-map-component.md) | 风格 B `S08` 地图扩展组件（MapLibre） |
| [references/components.md](references/components.md) | 风格 A 组件与动效手册 |
| [references/screenshot-framing.md](references/screenshot-framing.md) | 保真截图背景画布适配规则 |
| [references/image-prompts.md](references/image-prompts.md) | 配图类型、比例与提示词参考 |
| [references/presenter-mode.md](references/presenter-mode.md) | 演讲者视图、备注结构与观众屏同步契约 |
| [references/checklist.md](references/checklist.md) | 质量检查清单（P0/P1/P2/P3 分级） |
