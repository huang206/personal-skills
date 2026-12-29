# 风格细节、版式表、字号阶梯与自检清单

本文件收纳从 `SKILL.md` 下沉的风格 A（电子杂志风）与风格 B（瑞士国际主义风）详细规格，按需读取，避免主入口上下文膨胀。

## 1. 常用模板类名预检表（原 §3.0）

写 slide HTML 前先读对应模板的 `<style>` 块；两套风格类名互不通用（同名 `h-hero` 在风格 A 为衬线，在风格 B 为无衬线）。

### 风格 A（`assets/template.html`）常见类
`h-hero` / `h-xl` / `h-sub` / `h-md` / `lead` / `kicker` / `meta-row` / `stat-card` / `stat-label` / `stat-nb` / `stat-unit` / `stat-note` / `pipeline-section` / `pipeline-label` / `pipeline` / `step` / `step-nb` / `step-title` / `step-desc` / `grid-2-7-5` / `grid-2-6-6` / `grid-2-8-4` / `grid-3-3` / `grid-6` / `grid-3` / `grid-4` / `frame` / `frame-img` / `img-cap` / `callout` / `callout-src` / `chrome` / `foot`

### 风格 B（`assets/template-swiss.html`）常见类
- 画布：`canvas-card` / `chrome-min`
- 排版：`h-hero`（无衬线 7.4vw weight 200）/ `h-statement`（9.6vw）/ `h-xl` / `h-md` / `t-cat`（SemiBold 600 小标）/ `t-meta`（mono uppercase）/ `lead` / `num-mega` / `mono`
- 卡片（四类互斥）：`card-ink` / `card-accent` / `card-fill` / `card-outlined`
- 网格：`grid-12` / `grid-2-9` / `grid-2-9-5` / `span-N`
- 时间线：`timeline-v` + `tl-node` + `tl-axis` + `dot` / `timeline-h` + `tl-h-node` + `tl-h-axis`
- 图表：`kpi-tower-row` + `bar-tower` / `h-bar-chart` + `bar-row` + `bar-fill` / `spec-bars` + `bar-vert`
- 装饰：`dot-mat`（SVG mask 实心点）/ `ring-mat`（描边圆）/ `cross-mat`（× 网格）/ `hr-hairline`
- 版式专属：`cover-split` / `closing-split` / `duo-compare` + `vrule` / `manifesto-top` + `ink-banner-full` / `three-forces` / `loop-diagram` / `matrix-fill` + `matrix-cell` / `brief-grid` + `brief-card` / `system-diagram` / `why-now-grid` / `four-cards` / `stacked-ledger` + `ledger-row` / `tech-spec` / `image-hero` + `hero-img-wrap` + `hero-overlay-block` + `hero-stats`
- 图片混排：`frame-img` / `fit-contain` / `r-21x9` / `r-16x9` / `r-16x10` / `h-22` / `h-26` / `swiss-img-split` / `swiss-img-grid` / `swiss-img-caption` / `swiss-keyline` / `swiss-lined`
- spacing token：`--sp-3` ... `--sp-13`（8/12/16/24/32/40/48/64/80/96/160 px）

## 2. 主题节奏规划（原 §3.0.5）

- 每页 section 必须带 `light` / `dark` / `hero light` / `hero dark` 之一，不要只写 `hero`。
- 连续 3 页以上同主题会造成视觉疲劳，须交替。
- 8 页以上至少包含 1 个 `hero dark` 与 1 个 `hero light`，正文页须有 `dark` 页制造呼吸。
- 每 3-4 页插入 1 个 hero 页（封面/幕封/问题/大引用）。
- 生成后可用 `grep 'class="slide' index.html` 核对主题节奏。

## 3. 版式映射表（原 §3.1）

### 风格 A（`references/layouts.md`，10 种骨架）

| Layout | 用途 |
| :--- | :--- |
| 1. 开场封面 | 第 1 页 |
| 2. 章节幕封 | 每幕开场 |
| 3. 数据大字报 | 抛硬数据 |
| 4. 左文右图（Quote + Image） | 身份反差 / 故事 |
| 5. 图片网格 | 多图对比 / 截图实证 |
| 6. 两列流水线（Pipeline） | 工作流程 |
| 7. 悬念收束 / 问题页 | 幕末 / 收尾 |
| 8. 大引用页（Big Quote） | 衬线金句 / takeaway |
| 9. 并列对比（Before / After） | 旧模式 vs 新模式 |
| 10. 图文混排（Lead Image + Side Text） | 信息密集的图文页 |

### 风格 B（先读 `references/swiss-layout-lock.md`，再读 `references/layouts-swiss.md`）

瑞士风默认进入 **Swiss locked mode**：正文页只能用 `S01-S22` 并写明 `data-layout="Sxx"`；首页/尾页新增版式仅限 `SWISS-COVER-ASCII` / `SWISS-CLOSING-ASCII`；SVG 只放几何图形，文字标签改用 HTML。地理/路线页使用 `S08 + Swiss Map Component`（详见 `references/swiss-map-component.md`）。

| Layout | 用途 |
| :--- | :--- |
| S01 Index Cover | 原始索引封面 |
| S02 Vertical Timeline + KPI | 演化对比 / 年代变迁 |
| S03 Split Statement | 核心论点 / 左右分屏 |
| S04 Six Cells | 6 项概念定义 |
| S05 Three Layers | 三层架构 |
| S06 KPI Tower | 4 项数据高度差 |
| S07 H-Bar Chart | 5-10 项排名比较 |
| S08 Duo Compare | Before/After 对照 |
| S09 Dot Matrix Statement | 大引述 / statement |
| S10 Split Closing | 收束页 |
| S11 Horizontal Timeline | 4-7 步流程 |
| S12 Manifesto + Ink Banner | 阶段性结论 |
| S13 Three Forces | 3 个对等概念深化 |
| S14 Loop Form | 自学闭环 / 自动化 |
| S15 Matrix + Hero Stat | 8-12 项矩阵 + 总数据 |
| S16 Multi-card Brief | 6 项快讯小卡 |
| S17 System Diagram | 三层架构 / 生态地图 |
| S18 Why Now | 三论点 + 数据支撑 |
| S19 Four Cards | 4 项等权特性 |
| S20 Stacked KPI Ledger | 纵向账单数据 |
| S21 Tech Spec Sheet | 产品规格 / benchmark |
| S22 Image Hero | 21:9 顶图 + 标题块 + 三列 KPI |

**多样性硬规则：** 7-8 页 deck 至少使用 6 个不同 S 编号版式，10 页以上至少 8 个；不允许连续 3 页使用同一种主体结构；2-3 张图用 S15/S16 网格改造，单张大图用 S22。

## 4. 图片比例、图文决策与字号阶梯（原 §3.2）

### 标准图片比例

| 场景 | 推荐比例 |
| :--- | :--- |
| S22 顶部主图 | `21:9`（主体放中央安全区，`object-position:center 35%`） |
| S15/S16 多图格 | 统一 `21:9` 或统一 `16:10`，不可混用 |
| 左文右图主图（风格 A） | `16:10` 或 `4:3` + `max-height:56vh` |
| 图片网格（风格 A） | 固定 `height:26vh`（不用 `aspect-ratio`） |
| 左小图 + 右文字 | `1:1` 或 `3:2` |
| 全屏主视觉 | `16:9` + `max-height:64vh` |
| 图文混排小插图 | `3:2` 或 `3:4` |

默认不用 `align-self:end`；贴底需使用 `.nav-safe-bottom` / `.nav-safe-bottom-tight`。

### 图文混排决策树

- **证据截图 / UI / 代码 / dashboard：** 保真优先，读 `references/screenshot-framing.md`，用内置背景画布 + `.fit-contain`，不裁掉关键文字。
- **按槽位重生成的信息图 / 插图：** 按槽位铺满（`.frame-img.r-21x9` / `.frame-img.r-16x10`），不自带页眉/页脚/页码/边框。
- **照片 / 人物 / 产品：** 标准比例 + 明确 `object-position`，主体不被裁切。
- **文字压图 / 全屏主视觉：** 至少保留约 30% 低细节 quiet-zone；不满足则改分栏。
- **多图组：** 统一比例、高度、容器处理与 caption 密度。
- **风格 B 额外要求：** 容器直角、无阴影、无圆角；白底信息图不套 `.swiss-keyline` 外框（需强调只用 `.swiss-lined` 顶线）。

### 中文大标题字号分档（风格 B）

| 标题形态 | 推荐字号 |
| :--- | :--- |
| 1 行，<= 8 字 | `min(6.4vw,11.2vh)` |
| 2 行，每行 <= 8 字 | `min(5.8vw,10.2vh)` |
| 2 行，任一行 9-12 字 | `min(5.2vw,9.2vh)` |
| 3 行或更长 | 优先改写；不得已用 `min(4.6vw,8.2vh)` |

### 瑞士风最小字号与字重阶梯（风格 B）

- 最小字号：正文 `18px`，卡片描述/列表/时间线/caption `16px`，meta/kicker/mono/图表标签 `14px`。内容放不下则删字或拆页，不压字号。
- 字重阶梯：`>= 8vw` 用 `200`；`4-7.9vw` 用 `200-300`；`1.8-3.9vw` 用 `300-400`；`16-20px` 用 `400-500`；`13-15px` 用 `500-600`。
- 同页小字字重 >= 大字字重；16px 正文禁止 weight 300；反白大标题内英文强调 `italic + weight 300`，中文用 `font-weight:400`（不用斜体）。

### 配图与截图约定

- 存放路径：`项目/XXX/ppt/images/{页号}-{语义}.{ext}`（单张 >= 1600px 宽，总大小 <= 10MB）。
- Codex 环境如需生成配图，仅在初稿完成后主动询问一次，读 `references/image-prompts.md`；不默认生成。

## 5. 风格 A 与风格 B 视觉必查清单（原 §4）

### 风格 A · 电子杂志风（7 项）
1. 大标题必须是衬线字体（非衬线说明漏做 `h-hero` 类预检）。
2. 图片网格只用 `height:Nvh`，不用 `aspect-ratio`。
3. 图片不用 `align-self:end` 堆底。
4. 图片仅用标准比例（16:10 / 4:3 / 3:2 / 1:1 / 16:9）。
5. 中文大标题 <= 5 字且 `nowrap`。
6. 用 Lucide 图标，不用 emoji。
7. 标题衬线、正文非衬线、元数据等宽。

### 风格 B · 瑞士国际主义（24 项）
1. 全程无衬线（禁 `--serif`）。
2. 整份 deck 仅用一个 accent 色。
3. 禁止渐变 / 阴影 / 圆角（rule 横线除外）。
4. 主标题与正文比例 >= 8:1。
5. 大字号双约束限高：`min(Xvw, Yvh)`。
6. 大字字重 200（禁 600/700/800 大字）。
7. `card-ink` / `card-accent` / `card-fill` / `card-outlined` 四类互斥不混用。
8. 多卡并列统一样式；突出项最多一张 `card-accent`。
9. 直角到底，装饰用 8x8 方块不用圆点。
10. 图标用 Lucide，不手画 SVG。
11. 时间线 axis 列固定 12px + dot 绝对定位。
12. 章节级标题与内容间距 >= 9vh。
13. 每页匹配语义化动效 recipe。
14. `playSlide` 入口 `[data-anim]` 先置 opacity:1。
15. ESC 索引缩略图 `[data-anim]` 可见。
16. 中文字体兜底 `"Microsoft YaHei UI", "Noto Sans SC"`。
17. 字体粗细体例：大字 200 / 正文 300-400 / `t-cat` 600 / `t-meta` mono uppercase。
18. 保留 `B` 键低功耗静态模式提示与行为。
19. 装饰元素严格在 grid 内不贴边。
20. 内容收尾不超 93vh（nav 在 ~97vh）。
21. `.frame-img` 直角无阴影，边界仅用 hairline。
22. S15/S16/S22 同组图片比例、高度、边距一致；原图信息图加 `.fit-contain`。
23. S15/S16 须带 caption 锚点；S22 必选 KPI/说明；数据版式必须有真实数据。
24. 区分通用版式（S03/S08/S11/S19）、数据版式（S06/S07/S20/S21/S22）与结构版式（S14/S15/S17）。

## 6. 核心设计原则与参考作品

### 风格 A · 电子杂志风
1. 克制优于炫技（WebGL 背景仅在 hero 页透出）。
2. 结构优于装饰（不用阴影和浮动卡片，靠字号对比与留白）。
3. 层级由字号和字体共同定义。
4. 图片只裁底部，网格固定 `height:Nvh`。
5. 节奏靠 hero 与正文交替。
6. 术语统一（Skills 就是 Skills）。

参考：歸藏 "一人公司：被 AI 折叠的组织"（2026-04-22，27 页）、*Monocle* 版式、Garry Tan "Thin Harness, Fat Skills" demo。

### 风格 B · 瑞士国际主义风
1. 单一锚点色。
2. 极致字号对比（>= 8:1，KPI 为 Data Hero）。
3. 无衬线只此一家（Inter / Helvetica / Noto Sans SC）。
4. 直角纯色，无渐变/阴影/圆角。
5. 网格至上（12-col grid，左对齐 + 非对称留白）。
6. 1px Hairline 分割线。
7. 点阵装饰仅在 hero 页透出。

参考：Massimo Vignelli（NYC Subway / Unimark）、*Helvetica Forever*、Josef Müller-Brockmann 网格系统、Acne Studios / Off-White / IKEA / Beck Design。
