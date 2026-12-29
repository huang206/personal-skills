---
name: design-doc-mermaid
description: Create Mermaid diagrams (flowchart, sequence, class, ER, state, C4, architecture) from text or source code. Default for GitHub wiki. Use when asked to create a diagram, generate mermaid, document architecture, or convert code to diagram. PlantUML is only for leftover types. Confluence needs PNG/SVG as well as the fence.
---

# Mermaid Architect

Generate accurate, high-contrast, validated Mermaid diagrams and architecture docs by loading only the specialized guide needed for the request.

## Grounded Code-to-Diagram Rules

1. **Read before drawing:** Every component node, service boundary, API call, table, and data store in a code-derived diagram must trace directly to files, configs, or symbols actually read in the current session. Never invent layers from directory names or framework folklore.
2. **Mark unknowns openly:** Omit speculative arrows or label unobserved runtime dependencies as `[unverified]`.
3. **One diagram, one question (Occam's Razor):** Produce the single clearest view that answers the request. Do not generate 3-4 redundant diagrams unless the user asks for multiple views.
4. **Plain-text labels by default:** Use clean, emoji-free labels by default so diagrams stay portable and match plain-text repository standards. Load [references/guides/unicode-symbols/guide.md](references/guides/unicode-symbols/guide.md) only when the user explicitly requests icons or emojis.
5. **Validate before shipping:** Never embed an unvalidated diagram when a validator (`extract_mermaid.py --validate`, `resilient_diagram.py`, or `mmdc`) is available.

## Diagram Readability and Styling

- Keep connector edge labels short (`<= 4` words or `<= 8` CJK chars); move conditions, ports, or payloads into node text or surrounding prose.
- Quote node labels containing parentheses, brackets, or colons (for example `id["Label (v2)"]`) and avoid raw HTML tags inside labels.
- Prefer `flowchart TD` when branches have wide or CJK labels.
- Always specify `color:` inside every `classDef` for high contrast (light fill -> dark text, dark fill -> light text):

```mermaid
flowchart TD
    classDef primary fill:#90EE90,stroke:#333,stroke-width:2px,color:darkgreen
    classDef secondary fill:#87CEEB,stroke:#333,stroke-width:2px,color:darkblue
    classDef database fill:#E6E6FA,stroke:#333,stroke-width:2px,color:darkblue
    classDef error fill:#FFB6C1,stroke:#DC143C,stroke-width:2px,color:black
```

## Target Delivery Matrix

| Target | What to ship |
| :--- | :--- |
| GitHub wiki / GFM | Fenced `mermaid` block. Default for class, ER, state, sequence, flowchart, and C4 (fall back to `flowchart TD` if C4/architecture-beta/block-beta fails to render). |
| Confluence / Notion / Word / PDF | Both the Mermaid fence and rendered PNG/SVG (`scripts/resilient_diagram.py` or `mmdc`), because those platforms do not render raw Mermaid reliably. |
| Leftover UML types | PlantUML is opt-in only for Salt wireframes, use case, timing, ArchiMate, nwdiag, and WBS (ship as PNG/SVG). |

## Resilient Workflow and Utilities

Load [references/guides/resilient-workflow.md](references/guides/resilient-workflow.md) for the full validation and recovery flow.

### Generate with Validation and Recovery

```bash
python3 <skill-dir>/scripts/resilient_diagram.py \
    --code "flowchart TD; A-->B" \
    --markdown-file design_doc \
    --diagram-num 1 \
    --title "process_flow" \
    --format png \
    --json
```

Outputs `./diagrams/<markdown_file>_<num>_<type>_<title>.mmd` and `.png`. On syntax errors:

1. Check [references/guides/troubleshooting.md](references/guides/troubleshooting.md) first (28 documented Mermaid errors).
2. If unresolved, use the active harness's web search tool to verify Mermaid syntax for the current version.
3. Re-run validation before inserting the diagram into Markdown.

### Extract, Validate, and Convert Existing Diagrams

```bash
# List or validate diagrams inside a Markdown file
python3 <skill-dir>/scripts/extract_mermaid.py document.md --list-only
python3 <skill-dir>/scripts/extract_mermaid.py document.md --validate

# Replace fenced blocks with rendered image links (for Confluence/PDF)
python3 <skill-dir>/scripts/extract_mermaid.py document.md --replace-with-images \
    --image-format png --output-markdown output.md

# Convert .mmd to SVG/PNG
python3 <skill-dir>/scripts/mermaid_to_image.py diagram.mmd output.svg --theme dark --background white --width 1200
```

If scripts or `mmdc` are unavailable in the current environment, keep the diagram clean and note explicitly that syntax validation was skipped.

## On-Demand Resource Routing

Load only the guide(s) matching the request:

| User Request | Load This |
| :--- | :--- |
| Activity diagram, workflow, process flow | [references/guides/diagrams/activity-diagrams.md](references/guides/diagrams/activity-diagrams.md) |
| Deployment, infrastructure, cloud, K8s | [references/guides/diagrams/deployment-diagrams.md](references/guides/diagrams/deployment-diagrams.md) |
| System architecture, components | [references/guides/diagrams/architecture-diagrams.md](references/guides/diagrams/architecture-diagrams.md) |
| API interactions, sequence diagram | [references/guides/diagrams/sequence-diagrams.md](references/guides/diagrams/sequence-diagrams.md) |
| Class, ER, state, GitHub wiki, walkthrough | [references/guides/wiki-ticket-and-github.md](references/guides/wiki-ticket-and-github.md) plus matching type guide |
| General Mermaid syntax reference | [references/mermaid-diagram-guide.md](references/mermaid-diagram-guide.md) |
| Code-to-diagram master guide | [references/guides/code-to-diagram/README.md](references/guides/code-to-diagram/README.md) |
| Framework examples | [examples/spring-boot/README.md](examples/spring-boot/README.md), [examples/fastapi/README.md](examples/fastapi/README.md), [examples/react/README.md](examples/react/README.md), [examples/python-etl/README.md](examples/python-etl/README.md), [examples/node-webapp/README.md](examples/node-webapp/README.md), [examples/java-webapp/README.md](examples/java-webapp/README.md) |
| Design document templates | [assets/architecture-design-template.md](assets/architecture-design-template.md), [assets/api-design-template.md](assets/api-design-template.md), [assets/feature-design-template.md](assets/feature-design-template.md), [assets/database-design-template.md](assets/database-design-template.md), [assets/system-design-template.md](assets/system-design-template.md) |
| Syntax error troubleshooting | [references/guides/troubleshooting.md](references/guides/troubleshooting.md) |
| Icons/emojis explicitly requested | [references/guides/unicode-symbols/guide.md](references/guides/unicode-symbols/guide.md) |
