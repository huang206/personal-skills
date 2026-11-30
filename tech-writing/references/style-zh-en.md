# Chinese and English Technical Style Guide

Apply these syntactic, terminological, and typographic rules during Pass 1 drafting and
Pass 2 tightening. Keep code blocks, CLI flags, config keys, and verbatim error strings
untouched.

## 1. Chinese Technical Writing Rules (Adapted from `ruanyf/document-style-guide`)

### Sentence Length and Modifier Depth

- **Clause budget:** Target 25 Chinese characters or fewer per clause. Sentences of 30–39
  characters are acceptable only with one clear dependency. Split any sentence over 40
  characters into separate clauses or sentences. `scripts/lint.py` flags sentences over 40
  units (one unit per Chinese character or Latin token).
- **Unstack noun modifiers:** Break nested `……的……的` chains before a noun. Place the
  condition or actor in a leading clause.
  - *Avoid:* `当在生产环境中出现由上游超时引发的下游节点配置状态未能及时同步的问题时……`
  - *Prefer:* `生产环境中，上游超时可能导致下游节点未能及时同步配置。此时……`

### Strip Empty Support Verbs

Replace `"support verb + nominalized verb"` with the direct action verb or measurable effect.

| Weak Pattern | Direct Replacement |
| :--- | :--- |
| `对参数进行校验` | `校验参数` |
| `做出路由判断` | `判断路由` |
| `开展压测评估` | `压测评估` / `评估……性能` |
| `实现资源隔离` | `隔离资源` |
| `起到限流的作用` | `限制流量` / `限流` |
| `带来显著的性能提升` | State the measured delta (`P99 从 [实测值] 降至 [实测值]`) or the mechanism; never invent numbers |
| `赋能服务治理 / 助力业务` | State the concrete capability (`支持按租户限流`) |

### Active Voice, Positive Framing, and Pronouns

- **Active voice:** Name the concrete component or operator performing the action. Replace
  translationese passives (`该请求将被网关拦截并被路由至……` -> `网关拦截该请求后路由至……`).
- **Positive form:** Replace double negatives (`并非不支持` -> `支持`; `不能不考虑` -> `必须考虑`).
- **Unambiguous pronouns:** `其 / 该 / 此 / 这 / 它` must resolve to one clear antecedent in the
  preceding clause. When two candidate nouns appear, repeat the exact component name instead
  of using `其` or `它`.
- **De / Di / De (`的 / 地 / 得`):** Adjective/modifier + `的` + noun (`稳定的连接`); adverb +
  `地` + verb (`顺序地写入`); verb + `得` + complement (`收敛得更快`).

### Mixed Chinese-English Typography and Numbers

Apply these formatting rules across prose, headings, lists, and table cells (never inside
code fences or inline code):

1. **CJK-Latin spacing:** Insert exactly one half-width space between Chinese characters and
   Latin letters or inline code (e.g., 使用 `Redis` 缓存、配置 `timeout` 参数). Do not add
   spaces next to full-width Chinese punctuation (e.g., 使用 `Redis`，避免……).
2. **Punctuation width:** Use full-width Chinese punctuation (`，。：；？！（）“”`) in Chinese
   prose. Use half-width punctuation inside English sentences, code, URLs, and file paths.
   For nested quotes in Chinese, use `“……‘……’……”`.
3. **Arabic numerals:** Use Arabic numerals for technical counts, versions, timeouts, sizes,
   and concurrency (`3 个副本`, `v2.4.1`, `retry=3`), not Chinese characters (`三个副本`).
4. **CJK-digit spacing:** Stay consistent within a document. Default rule: put a space
   between Chinese and numbers paired with Latin units (`超过 50 ms`, `占用 16 GB 内存`,
   `限制为 100 QPS`); keep pure Chinese counters compact or spaced consistently (`3 个节点`
   or `3个节点`, never mixed in one file).
5. **Ellipsis, dashes, and ranges:** Use standard six-dot Chinese ellipsis `……` (not `...` or
   `......`). Use `——` sparingly; prefer parentheses or a new clause. Use consistent range
   notation (`20~50 ms` or `20-50 ms`) without spaces around the connector.
6. **Heading hierarchy:** `H1` (`#`) is the document title only; body sections start at `H2`
   (`##`). Never skip levels (`##` directly to `####`).

---

## 2. English Technical Writing Rules (Strunk / BLUF)

When drafting or editing English documents (or English sections):

1. **Paragraph as unit of composition:** One topic per paragraph, led by a claim-first topic
   sentence (BLUF). Keep paragraphs to 3–5 sentences in technical specs.
2. **Active voice with concrete actors:** State who does what (`"The scheduler evicts idle
   pods"` rather than `"Idle pods are evicted"`). Eliminate false agency where abstract nouns
   perform human actions (`"The latency spike triggers a fallback"` is concrete; `"The
   architecture celebrates simplicity"` or `"The decision emerges"` is slop).
3. **Positive form:** State what something is or does (`"returns an error"` rather than
   `"does not succeed"`).
4. **Parallel structure and acronyms:** Keep list items, table columns, and sibling headings
   in matching grammatical form. Expand unfamiliar acronyms on first use (`Write-Ahead Log
   (WAL)`).

### English Wordiness Cut Table

| Wordy / Weak | Direct Replacement |
| :--- | :--- |
| `in order to` | `to` |
| `due to the fact that` | `because` |
| `a number of` | exact count or `several` |
| `prior to` / `subsequent to` | `before` / `after` |
| `at this point in time` | `now` / `currently` |
| `utilize` / `leverage` | `use` |
| `facilitate` | `enable` / `run` / `route` (exact verb) |
| `in the event that` | `if` |
| Filler `-ly` adverbs (`importantly`, `seamlessly`, `effortlessly`, `fundamentally`) | Delete or state the concrete condition |

---

## 3. Bilingual and Code-Mixed Terminology Policy

1. **Keep English technical terms when translation loses precision:** Terms such as
   `backpressure`, `idempotency`, `quorum`, `tail latency`, `sidecar`, `zero-copy`, or
   `circuit breaker` may remain in English or appear once as `背压（backpressure）`, then stay
   in one chosen form throughout the document.
2. **One canonical name per concept:** If a component is named `OrderGateway` or `路由网关`,
   never alternate with `订单入口`, `该网关模块`, or `本系统组件` in nearby paragraphs.
3. **Preserve exact identifiers:** Never translate or re-case config keys, API endpoints,
   CLI commands, SQL columns, environment variables, or enum values.
