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

NotebookLM's video overview flow exposes formats, a visual style selector and a steering prompt. Options change; confirm in the flow and in the official docs:
[Generate Video Overviews](https://support.google.com/notebooklm/answer/16454555) and [Cinematic Video Overviews](https://blog.google/innovation-and-ai/products/notebooklm/generate-your-own-cinematic-video-overviews-in-notebooklm/).

| Format | Summary | Visual look control |
|---|---|---|
| Cinematic | Immersive, story-driven video with animation and rich visuals; Gemini picks narrative, style and format per source, so technical videos need a 2D diagram medium and explicit bans to avoid generated 3D imagery | No style selector; steer the look in the steering prompt |
| Explainer | Structured narrated overview across sources | Visual Style selector: Classic, Whiteboard, Watercolor, Retro Print, Heritage, Paper-craft, Kawaii, Anime, Auto-select, Custom |
| Short | About 60 seconds, key concepts only | No style selector |

Notes: Cinematic is 18+ and English only (at launch it was also limited to Google AI Ultra). Visual Style applies to Explainer only (18+), not Cinematic or Short. Custom is a short text description of the look, available with Explainer.

### Cinematic steering recipes

Prompt cannot reliably choose a built-in Explainer style in Cinematic; describe the visual world instead. One world per prompt, 1-3 sentences, concrete nouns. Note: naming `3D render`, `live action` or `cinematic` as the medium asks for that look in every scene; for technical corpora name a flat 2D diagram medium first.

| Lever | What to name | Example fragment |
|---|---|---|
| Medium | Flat 2D diagram, technical blueprint, ink illustration, whiteboard linework, 2D vector animation; reserve 3D render and live action for narrative videos | "flat 2D technical blueprint drawings with thin white linework on dark navy" |
| Palette | Two or three colors and what each marks | "navy ground, amber for the hot path, mint for cached data" |
| Lighting and depth | Mood and depth cues - flat and even for diagrams | "flat even lighting, no shading; amber outline marks the hot path" |
| Motion and camera | Gentle 2D pan, labelled callout, step highlight, static diagram; avoid orbit and exploded 3D views | "gentle 2D pans and step highlights over labelled block diagrams" |
| On-screen text | Short, exact labels; forbid long copy | "label boxes with the exact package names from the docs; never invent labels" |
| Avoid | Failure modes from the source domain | "avoid photoreal faces, 3D renders, generic server-rack stock art and garble" |

Example steering prompt for a backend pipeline:

```text
Create a video overview of how <project> ingests and validates requests.
Visual direction: a flat 2D technical blueprint world - dark navy background, thin cyan linework, amber highlight on the retry path. Labelled block diagrams, 2D cutaways and simple charts; gentle 2D pans. Use short on-screen labels copied from the docs. Avoid 3D renders, photoreal people, stock datacenter photos and invented UI.
Prefer numbered diagrams, labelled boxes and 2D schematics for every mechanism; use generated illustrations only for the opening hook and at most two other scenes.
Explain the pipeline in order, then the non-obvious details, then the design trade-offs. Every claim must cite a source doc; name gaps instead of guessing.
```

### Diagram-first worlds (default for pipelines, code and data)

Technical corpora are mostly flows, mechanisms and numbers. Map each content type to a form in the steering prompt, then describe the palette. Ask for a diagram first; generated illustrations are the exception for the hook or an analogy.

| Content | Form to ask for | Avoid |
|---|---|---|
| Pipeline, flow, architecture, steps | Numbered block diagram or flow chart with directional arrows and exact box labels | AI-generated or 3D scene standing in for the flow |
| State machine, race, sequence, loop | 2D ring, column or swimlane schematic | Animated 3D object |
| Numbers, comparison, distribution | Simple 2D bar or line chart from doc values | Generated chart image |
| Mechanism, data structure, hardware | Flat 2D line drawing, cutaway or labelled schematic | Photoreal render |
| Hook, analogy, mood | One generated illustration matching the palette | An illustration for every section |

- **Cap generated illustrations** in the prompt (for example, only the opening hook and at most two other scenes) and name what to avoid: `3D renders, photoreal people, exploded 3D cutaways, stock imagery, invented code or UI`.
- **Use Explainer for a repeatable 2D look.** If a Cinematic run still drifts to 3D or photoreal imagery, switch to Explainer with `Whiteboard`, `Classic` or `Custom` ("flat technical blueprint and labelled 2D diagrams") instead of fighting the prompt.

### Steering individual visual elements

Ask in the same steering prompt; make one concrete request per element and keep it short. The prompt is a request, not a per-scene switch: there is no image or diagram editor inside the flow, so a wrong visual means editing the prompt or source and regenerating.

```text
Visual elements:
- Show the request flow as a three-step diagram (gateway, validator, store) with arrows in that order; label boxes with those exact words.
- Show the latency numbers from 02-the-pipeline.md as a simple 2D bar chart; use only the values in that doc.
- Prefer diagrams and 2D schematics for every mechanism; use a generated illustration only for the opening hook and at most two other scenes.
- Use short on-screen labels copied from the docs; no paragraphs of text, no invented code or UI, no 3D renders or photoreal imagery.
```

| Element | Prompt asks for | Source prep that makes it work | Common failure |
|---|---|---|---|
| Generated illustrations (sparingly) | One subject per idea, flat 2D medium, capped scene count | Concrete example in prose; label ILLUSTRATION examples | Stock filler, wrong object, style drift, AI art replacing a diagram, 3D or photoreal filler |
| Diagrams | Flow name, node order, direction, exact box labels | ASCII or Mermaid diagram plus a walking paragraph | Reversed arrows, merged or extra steps, a flow drawn as an AI scene |
| On-screen text | Title cards and short labels, exact strings | One canonical short name per concept in the glossary | Misspelled or garbled labels, walls of text |
| Charts | Series, unit, values, chart type, 2D | Numbers restated in prose with unit and source | Invented data, wrong axis, misleading scale |
| Code or UI | Usually avoid; use a box label and narration | At most 15 lines excerpt plus explanation | Hallucinated identifiers, fake interfaces |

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
