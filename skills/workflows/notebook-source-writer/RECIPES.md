# Notebook Source Writer - Templates & Recipes

Templates for [SKILL.md](SKILL.md). Names and paths are generic; adapt them to the repository, keep the shape.

## 1. Output layout

```text
notebook/<slug>/
  00-overview.md          # anchor source: what the repo does, three ideas, map of docs
  01-<topic>.md           # one pipeline, subsystem, concept or decision
  02-<topic>.md
  ...
  PROMPTS.md              # not a source; upload order, overview prompts, questions, checks
```

- Upload `00-overview.md` and the numbered docs. Never upload `PROMPTS.md`.
- Number docs in reading order; `order` in frontmatter matches the filename prefix.
- Keep `notebook/` at the repo root, outside `docs/`, so it does not trip `docs-architect`'s `docs_lint.py`. If a project requires the corpus inside `docs/`, place it under `docs/guides/<slug>/` with standard `docs-architect` frontmatter (`status`, `project`, `date`, `related`).

## 2. Corpus plan template

Present this table to the user before writing bodies.

| # | File | Idea (one sentence) | Kind | Sources |
|---|---|---|---|---|
| 0 | `00-overview.md` | What the repo does and the three ideas worth a video | overview | `README.md`, entry points |
| 1 | `01-<topic>.md` | The core concept and why it exists | concept | `path:line`, ADR |
| 2 | `02-<pipeline>.md` | How a request flows from entry to output | pipeline | `path:line` |
| 3 | `03-<decision>.md` | The trade-off behind a design choice | decision | ADR, `path:line` |

Scope and exclusions: list subsystems deliberately left out.

## 3. Source doc template

````markdown
---
title: The ingest pipeline
order: 2
source_commit: 0123456789abcdef0123456789abcdef01234567
topic: pipeline
related: [00-overview.md, 01-the-core-idea.md]
---

# The ingest pipeline

## Why it matters

One short paragraph in plain language: the problem this solves and why a viewer should care.

## Glossary

- **Term**: one-sentence definition.
- **Term**: one-sentence definition.

## The idea

The mental model in one paragraph. Add an analogy only if it stays honest.

## How it works

One sentence that names the flow, then a Mermaid or ASCII diagram (required for pipeline, mechanism and loop docs; optional for reference or decision docs):

```mermaid
flowchart LR
  A[Step one] --> B[Step two] --> C[Step three]
```

A paragraph that walks the diagram in order, naming each box and the arrow direction.

1. **Step name.** What enters, what happens, what leaves. Cite `path:line`.
2. **Step name.** What enters, what happens, what leaves. Cite `path:line`.

## Walk through the code

What to notice in this excerpt, then the excerpt (at most 15 lines), then what it means.

## Non-obvious details

- **Surprise or edge case.** Why it happens and what it implies. Cite `path:line`. Label OBSERVED, DESIGNED, INFERRED or ILLUSTRATION.

## A worked example

A real request, record, test or command trace. Label it ILLUSTRATION if it is constructed.

## What we did not verify

- Items read but not executed, or behavior inferred from tests only.

## Recap

Three to five sentences a narrator can say aloud, ending with the one sentence to remember.
````

Keep the required headings (`Why it matters`, `Glossary`, `How it works` or `The pipeline`, `Non-obvious details`, `Recap`). Extra headings are allowed between them.

## 4. Worked example excerpt

```markdown
## Non-obvious details

- **The parser retries once on a partial line.** The loop keeps the last incomplete chunk and re-reads it on the next call, so a split record is not lost (`internal/ingest/reader.go:142-151`). OBSERVED.
- **The retry cap is configured, not constant.** The design doc proposed a fixed limit of three; the code reads `max_retries` from config (`internal/ingest/reader.go:88`). DESIGNED versus OBSERVED.
```

## 5. Code excerpt rules

- At most 15 lines per excerpt, 1-3 excerpts per doc.
- Name the file and lines in the sentence before the excerpt; use the same `path:line` form the validator checks.
- Say what to notice before the code and what it means after it; never let a code block stand alone.
- Trim unrelated branches with `...` and say so; never paste whole functions or generated files.
- Excerpts are quotes from `source_commit`, not retyped approximations.

## 6. NotebookLM prompt pack

`PROMPTS.md` is a working sheet for the user. Template:

```markdown
# Prompt pack

## Upload

Upload every `.md` file in this folder except this one, in numeric order.
Pinned commit: `<sha>`.

## Video overview setup

Format: Cinematic (story-led) or Explainer (diagram-led). Language: English.
Visual Style (Explainer only): <Auto-select | Classic | Whiteboard | Watercolor | Retro Print | Heritage | Paper-craft | Kawaii | Anime>. Prefer Whiteboard, Classic or Custom flat 2D for technical pipelines and mechanisms. If Custom, paste the visual direction below into the style description.

## Video overview steering prompt (Cinematic)

Create a video overview for <audience> who want to explain <goal>.
Visual direction: <one visual world - flat 2D diagram style, palette, background, motion>. Avoid <3D renders, photoreal people, stock imagery, garbled text>.
Emphasize: <doc 1>, <doc 2>. Cover: <topic A>, <topic B>. Tone: <clear, technical, measured>.
Do not invent facts, numbers or code references; every claim must cite a source doc.
If the sources do not cover a question, say so instead of guessing.
Explain the pipeline in order, then the non-obvious details, then the design trade-offs.

Visual elements:
- Show <flow> as a numbered diagram with boxes in this order and arrows in that direction: <box 1>, <box 2>, <box 3>. Label boxes with those exact words.
- Show <numbers> from <doc> as a simple 2D bar chart using only those values.
- Prefer diagrams, labelled boxes, 2D schematics and simple charts for every mechanism; use generated illustrations only for the opening hook and at most <N> other scenes. No 3D renders, no photoreal imagery, no invented code or UI.

## Producer notes review

Before generating, read the draft producer notes and fix:
- [ ] Every claim traces to a source doc; no invented numbers or code references.
- [ ] The arc matches `00-overview.md`: hook, mechanism, twist, recap.
- [ ] Terms are defined before use; no jargon skipped the glossary.
- [ ] Excluded subsystems stay out.
- [ ] One visual world throughout; no style drift between scenes.
- [ ] Every flow, mechanism and number is planned as a diagram, schematic or 2D chart; generated illustrations stay within the cap and never replace a diagram.
- [ ] Technical scenes use flat 2D linework or schematic form; no 3D render or photoreal scene stands in for a flow.

## Audio overview prompt

<Same structure tuned for a conversation: audience, focus, exclusions, tone.>

## Study questions

1. <Question answerable from one doc>
2. <Question that spans two docs>

## Verify the generated output

- [ ] Every citation resolves to a source doc.
- [ ] No number or claim appears that is absent from the docs.
- [ ] Code references match `source_commit`.
- [ ] The arc follows `00-overview.md`: hook, mechanism, twist, recap.
- [ ] Terms are defined before use; no jargon skipped the glossary.
- [ ] Visual error checkpoint: no garbled on-screen labels, invented UI or code, style drift, reversed diagram direction, 3D or photoreal filler where a diagram belongs, or an illustration for every scene.
```

## 7. Formats, styles and visual steering

The canonical format matrix, diagram-first form table, Cinematic steering levers, example steering prompt, element-steering table, and visual error checkpoint moved to [VISUAL_STEERING.md](VISUAL_STEERING.md) to avoid duplication with [SKILL.md §7](SKILL.md#7-formats-styles-and-visual-steering).

## 8. Validator reference

Run from the skill directory or by path:

```bash
python3 scripts/check_corpus.py notebook/<slug> --repo .
python3 scripts/check_corpus.py notebook/<slug> --repo . --strict
python3 scripts/check_corpus.py notebook/<slug> --repo . --max-words 2500
python3 scripts/check_corpus.py notebook/<slug> --repo . --lang es --strict
```

Checks (stdlib only, read-only):

| Check | Level |
|---|---|
| `00-overview.md` and `PROMPTS.md` exist | error |
| Frontmatter has `title`, integer `order`, `source_commit` | error |
| Frontmatter `related` paths resolve inside repo/corpus | error |
| H1 present and matches `title` | error |
| `order` unique; filename prefix matches `order` | error / warning |
| Word count under `--max-words` (default 2500) | error |
| Word count under 300 | warning |
| Placeholder markers `TODO`, `TBD`, `FIXME`, `XXX` (outside fenced/inline code) | error |
| Inline-code `path:line` or `path:start-end` stays within `--repo`, resolves at `source_commit` (when present in git) and is in range | error |
| Relative markdown links resolve (outside fenced/inline code) | error |
| Recommended headings (`Why it matters`, `Glossary`, `What we did not verify`, `Recap`; plus mechanism and `Non-obvious details` on topic docs; skipped when `--lang` is non-English) | warning |
| All docs share one `source_commit`; it looks like a commit hash | warning |
| `PROMPTS.md` mentions a video and an audio prompt | warning |

`--strict` promotes warnings to errors. Exit code 0 when no errors, 1 otherwise.

## 9. Failure modes

| Symptom | Cause | Guard |
|---|---|---|
| Video is generic | Docs summarize instead of explaining; no concrete example | One worked example and one non-obvious detail per doc |
| Video invents numbers | Number in prose with no source | Citation rule plus validator; prompts forbid invention |
| Citation points nowhere | Repo moved after writing | `source_commit` pin; validator resolves every ref |
| Video treats a plan as built | Doc mixed intent and code | DESIGNED versus OBSERVED labels |
| NotebookLM ignores a doc | Doc too large or overlaps another | Split by idea; keep under word budget |
| Viewer loses the thread | Jargon before definition; no arc | Glossary, plain-language hook, recap |
| Cinematic look ignores a style name | Visual Style styles do not apply to Cinematic | Describe medium, palette, motion in the steering prompt; or use Explainer |
| Generated labels or diagrams wrong | Image and motion models hallucinate text and UI | Visual error checkpoint in `PROMPTS.md`; short exact labels; verify before sharing |
| Video is all 3D or AI-generated images | Prompt named a single lush medium (e.g. 3D render, cinematic) and never mapped content to visual forms | Default to a flat 2D diagram world; map flows to diagrams, numbers to charts and mechanisms to 2D schematics; cap generated illustrations; switch to Explainer for a fixed 2D style |
| Diagrams missing; every idea is an illustration | Source docs contain no diagram anchors and the prompt never asks for diagrams | Put a Mermaid or ASCII flow plus walking paragraph in pipeline and mechanism docs; ask for each diagram in the steering prompt |
