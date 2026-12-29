# De-AI Audit Checklist and Quality Gate (Pass 2)

Run this audit after Pass 1 (Mode A) or directly on user-supplied text (Mode B). It
removes LLM writing tics while keeping technical rigor and a neutral engineering register.

## 1. Pass-2 Editing Contract

1. **Fact freeze:** Preserve every number, version, condition, hedge, code block, command,
   config key, schema name, and verbatim error message. Follow the Technical Content
   Preservation Red Line in `SKILL.md`.
2. **Remove, never add:** Edits delete or rephrase. Do not add causes, comparisons, actors,
   conditions, or recommendations the source does not state. An unsupported effect claim
   stays and gets `[待补充: 支撑数据]`; filler with no technical claim is deleted.
3. **Targeted intervention:** Leave clear, concise sentences alone. Change only sentences
   that show filler, ambiguity, structural tics, or typography violations.
4. **Engineering register:** Keep docs, designs, reports, and postmortems neutral and
   precise. Never add colloquial banter, rhetorical questions, personal anecdotes, or
   marketing lines to sound "human."
5. **Missing content is a gap, not an edit:** If the draft lacks Non-Goals, evidence, or
   alternatives, Pass 2 cannot supply them. List these gaps in the delivery note.
6. **Plain-language mechanism test:** For core mechanism paragraphs, check whether
   `input -> step -> outcome` remains clear once jargon and stacked nouns are stripped.
   Untangle obscure phrasing without adding facts; if the source omits a step, insert
   `[待补充: 具体机制]` instead of guessing.

---

## 2. Chinese AI-Writing Pattern Checklist (Adapted from `Humanizer-zh`)

### Category A: Inflated Significance and Corporate Hype

| Signal | Fix Action |
| :--- | :--- |
| `赋能`、`抓手`、`闭环`、`生态格局`、`全链路打通` | Replace with the concrete behavior the source states; if none is stated, delete |
| `颠覆性`、`里程碑式`、`划时代`、`不可或缺`、`至关重要` | Delete the hype word; keep the underlying claim if one exists |
| `无缝集成`、`无缝衔接`、`开箱即用`、`极致体验` | Keep the integration fact and drop the qualifier, or mark `[待补充: 接入步骤]` |
| `显著提升`、`极大优化`、`全方位保障` (without metrics) | Keep the claim, drop the degree word, add `[待补充: 实测指标]` |

### Category B: Throat-Clearing and Meta-Filler

- Delete and start with the claim: `值得注意的是`、`需要指出的是`、`需要说明的是`、`不可否认`、
  `显而易见`、`众所周知`、`从某种意义上说`、`归根结底`、`事实上`、`总而言之`、`综上所述`.
- Delete narration announcements: `本文将深入探讨……`、`接下来我们将详细解析……`、`让我们来看……`.
- Delete vague attribution (`业界普遍认为`、`多数团队反馈`) or replace it with the actual source.

### Category C: Translationese and Stacked Transitions

- **Overused AI tokens:** `深入探讨`、`格局`、`织锦/画卷`、`宝贵的`、`充满活力的`、`基石`、
  `双刃剑`、`重塑`.
- **Stacked transition openers:** Consecutive paragraphs or bullets starting with `此外`、`然而`、
  `同时`、`与此同时`、`不仅如此`、`另一方面`. Cut the connective when order is already clear;
  use an explicit causal or conditional link (`因为`、`若……则……`) when needed.
- **Passive translationese:** `被设计用来`、`被广泛认为`、`可以被观察到` -> active subject + verb.

### Category D: Structural Tics

- **Rhetorical binary contrast:** `不是 X，而是 Y`、`与其说是 X，不如说是 Y`、`不仅……而且……`
  used for rhetorical balance. State `Y` directly. Keep the contrast when it corrects a real
  technical misreading (`瓶颈不是 CPU，而是磁盘 IO`).
- **Padded lists of three:** Splitting a two-part fact into three items, or appending a generic
  third noun (`安全性、稳定性和可扩展性`). Keep the count the facts support.
- **Trailing summary tail:** `，从而显著提升了……` / `，为后续……奠定了坚实基础`. Cut the tail
  unless it states a specific, verifiable consequence.
- **Synonym cycling:** Rotating names (`订单服务 / 该微服务 / 此核心模块 / 订单引擎`) for one
  entity. Lock to one canonical name.
- **Formulaic endings:** `挑战与展望`、`未来可期`、`持续演进`. End with open questions, risks,
  or next actions.

### Category E: Formatting and Chatbot Leftovers

- **Bold-lead bullet walls:** Prose split into `- **优势一：** ...` lists. Use prose for
  reasoning and tables for multi-attribute comparisons.
- **Overused em-dashes (`——`) and quotes:** Replace excess `——` with periods, commas, or
  parentheses; remove scare quotes around ordinary technical terms.
- **Emoji headings or callout tags:** Remove all emoji.
- **Chatbot leftovers:** Strip `希望以上内容对你有帮助`、`如有其他问题请随时告诉我`.

---

## 3. English AI-Writing Pattern Checklist (Adapted from `humanizer` and `stop-slop`)

1. **Always cut:** `delve`, `tapestry`, `testament to`, `beacon`, `paradigm shift`,
   `seamless`, `effortless`, `holistic`, `game-changer`, `leverage` (use `use`).
2. **Cut unless the word has a concrete referent:** `landscape`, `navigate`, `crucial`,
   `pivotal`, `robust` (keep only with a stated guarantee), `underscore`, `foster`.
   `navigate to the settings page` and `a crucial section of the lock` are fine.
3. **Throat-clearing and emphasis crutches:** `Here's the thing:`, `Let's unpack this`,
   `Let's dive in`, `It's worth noting that`, `Importantly,`, `Crucially,`, `At its core,`,
   `The key takeaway is`, `Let that sink in`.
4. **Structural tells:**
   - Binary setups: `It's not X, it's Y` / `Not because X. Because Y.`
   - Dramatic fragments: `Speed. Simplicity. Scale.` or `X. That's it.`
   - Trailing `-ing` summary clauses: `..., ensuring seamless scalability` /
     `..., highlighting its resilience`.
   - Padded lists of three and forced parallelism.
   - False agency: abstractions performing human actions (`"The system chooses to embrace..."`,
     `"The numbers speak volumes"`).
   - Rhetorical self-Q&A: `"Why does this matter? Because..."` -> state the reason directly.

---

## 4. Quality Gate (Adapted from `stop-slop`)

Run `scripts/lint.py` first (see `SKILL.md`, Pass 2 step 4). Any unresolved lint `error`
caps Terminology & Typography at 6. Then score each dimension from 1 to 10.

| Dimension | Score 9–10 Criteria | Score <= 6 Warning Signs |
| :--- | :--- | :--- |
| **1. Directness** | Document and sections lead with conclusions (BLUF); no throat-clearing or meta-narration | Opens with broad background, `值得注意的是`, or announcement sentences |
| **2. Density** | Every sentence adds mechanism, constraint, evidence, or trade-off; nothing safely cuttable | Trailing summary tails, empty support verbs (`进行/实现`), padded bullet explanations |
| **3. Precision & Restraint** | Concrete actors, preserved hedges, no unbacked adjectives, honest `[待补充]` / `[待确认]` markers | Unverified `显著提升/robust/seamless`, escalated certainty, invented facts |
| **4. Structure & Rhythm** (Mode A only) | Follows the chosen blueprint; prose, tables, and lists match their roles; varied sentence length | Mixed Diataxis modes, stacked bold-lead bullets, padded triads, nested Chinese sentences over 40 characters |
| **5. Terminology & Typography** | One term per concept; consistent ZH-EN spacing and punctuation; intact code and flags; no emoji | Synonym cycling, missing CJK-Latin spaces, mixed punctuation width, skipped headings |

**Passing thresholds:**

- **Mode A:** all five dimensions, total `>= 40 / 50`, each dimension `>= 7`.
- **Mode B:** skip Structure & Rhythm (the source structure is kept), total `>= 32 / 40`,
  each dimension `>= 7`.

Revise failing dimensions before delivering. If a dimension fails only because material is
missing (no evidence, no Non-Goals), do not invent content to raise the score; report the gap.

**Output policy:** Keep the scorecard internal unless the user asks for scoring or audit
feedback.

---

## 5. Diff-Audit Output Format (When the User Requests Review Only)

If the user asks for review comments rather than a rewrite in Mode B, return a concise table
with no flattering preamble:

| Location | Pattern / Issue | Suggested Revision |
| :--- | :--- | :--- |
| Section 2, para 1 | Throat-clearing + empty support verb (`进行评估`) | Cut the opener; replace `进行评估` with `评估` |
| Section 4, bullet 2 | Unbacked hype (`无缝高可用`) + missing failure mode | Drop `无缝`; add `[待补充: 故障切换条件与超时]` |
