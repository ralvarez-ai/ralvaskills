# Notebook Source Writer - Formats, Styles & Visual Steering

Canonical reference for NotebookLM video formats, visual style controls, diagram-first form mapping, element steering, and verification checkpoints. Referenced from [SKILL.md §7](SKILL.md#7-formats-styles-and-visual-steering) and [RECIPES.md §7](RECIPES.md#7-formats-styles-and-visual-steering).

NotebookLM's video flow exposes three formats, a visual style selector (Explainer only), and a steering prompt. Options change; confirm in the flow and in the official docs:
[Generate Video Overviews](https://support.google.com/notebooklm/answer/16454555) and [Cinematic Video Overviews](https://blog.google/innovation-and-ai/products/notebooklm/generate-your-own-cinematic-video-overviews-in-notebooklm/).

## 1. Formats and visual look controls

| Format | What it is | Look control |
|---|---|---|
| **Cinematic** | An immersive, story-driven video with animation and rich visuals. It makes narrative, visual style and format decisions per source, so it leans toward generated scenes unless the steering prompt names a 2D diagram medium and forbids 3D and photoreal filler. | **No visual style selector.** The optional steering prompt is the only look lever. 18+, English only at launch (initially limited to Google AI Ultra). |
| **Explainer** | Structured narrated video that connects the points across sources. | **Visual Style selector:** Classic, Whiteboard, Watercolor, Retro Print, Heritage, Paper-craft, Kawaii, Anime, Auto-select, or Custom with a text description. 18+ for styles. |
| **Short** | A bite-sized overview of about 60 seconds. | No visual style selector. |

- **Cinematic steering prompt steers the look; it does not pick a built-in style.** Write the visual world in plain language: medium, palette, lighting, era, motion, camera and on-screen text. Do not write `Style: Watercolor` and expect the Explainer style. To get a deterministic built-in style, generate an Explainer and choose it in the Visual Style selector (or choose Custom there and describe the look).
- **One visual world, but choose the form per content type.** Keep one palette, background and line style across the video; vary the *form* with what each scene must show. Default to diagrams, charts and 2D drawings, and use a generated illustration only when a concept has no diagram form (usually the hook or one analogy). A list of clashing styles produces drift; one lush medium applied to everything produces AI images where diagrams belong.

## 2. Diagram-first form mapping (default for pipelines, code and data)

| Content | Preferred visual form | Avoid |
|---|---|---|
| Pipeline, flow, architecture, steps | Numbered block diagram or flow chart with labelled boxes and directional arrows | AI-generated or 3D scene standing in for the flow |
| State machine, race, sequence, loop | 2D ring, column or swimlane schematic | Animated 3D object |
| Numbers, comparison, distribution | Simple 2D bar or line chart from doc values | Generated chart image |
| Mechanism, data structure, hardware | Flat 2D line drawing, cutaway or labelled schematic | Photoreal render |
| Hook, analogy, mood | At most one generated illustration matching the palette | An illustration for every section |

- **Map every mechanism to a form in the steering prompt.** Name the diagram, chart or 2D schematic for each main idea, state a cap on generated illustrations (for example, only the opening hook and at most two other scenes), and forbid `3D renders, photoreal people, exploded 3D cutaways, stock imagery, invented code or UI` in technical videos. A prompt that names only a cinematic medium gets cinematic AI images in every scene.
- **Style is not a fact source.** The steering prompt sets focus, tone and look; every claim still comes from the corpus docs.
- **Describe visuals in prose, never as a shot list.** A diagram, flow or comparison in a source doc needs a paragraph that walks it; the video decides how to draw it. Source docs still carry no scene plan.
- **Use Explainer for a repeatable 2D look.** If a Cinematic run still drifts to 3D or photoreal imagery, switch to Explainer with `Whiteboard`, `Classic` or `Custom` ("flat technical blueprint and labelled 2D diagrams") instead of fighting the prompt.

## 3. Cinematic steering levers

One visual world per prompt, 1-3 sentences, concrete nouns. Naming `3D render`, `live action` or `cinematic` as the medium asks for that look in every scene; for technical corpora name a flat 2D diagram medium first.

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

## 4. Steering individual visual elements

The steering prompt can ask for a kind of visual, but it does not guarantee layout, exact framing or pixel-level control. There is no per-scene image editor; regenerate with a revised prompt or source when a visual is wrong.

```text
Visual elements:
- Show the request flow as a three-step diagram (gateway, validator, store) with arrows in that order; label boxes with those exact words.
- Show the latency numbers from 02-the-pipeline.md as a simple 2D bar chart; use only the values in that doc.
- Prefer diagrams and 2D schematics for every mechanism; use a generated illustration only for the opening hook and at most two other scenes.
- Use short on-screen labels copied from the docs; no paragraphs of text, no invented code or UI, no 3D renders or photoreal imagery.
```

| Element | Steer it with | Source-doc prep | Verify / common failure |
|---|---|---|---|
| Generated illustrations (sparingly) | Subject, 2D medium, mood and one clear visual per idea; cap the number of scenes | One concrete example or analogy for the hook; label ILLUSTRATION examples | Invented objects or people, stock filler, style drift, AI art replacing a diagram, 3D or photoreal filler |
| Diagrams and flows | Name the flow, node order, direction; ask for numbered steps, arrows, and exact box labels | ASCII or Mermaid flow plus a paragraph that walks it | Reversed arrows, missing/merged/extra boxes, misspelled labels, a flow drawn as an AI scene |
| On-screen text | Ask for short exact labels and title cards; list the exact strings | One canonical short name per concept in the glossary; avoid long sentences | Garbled or truncated text, extra copy, walls of text |
| Charts and graphs | Name the series, unit, values, chart type (2D); point to the table | Restate every number with unit and source in prose | Invented values, wrong axis or units, misleading scale |
| Code and UI | Avoid unless the exact excerpt is in the source; prefer box labels and narration | Short excerpt (at most 15 lines) plus what to notice | Invented identifiers, fake menus or UI |

## 5. Review gate and visual error checkpoint

- **Never ask a video for data the docs do not contain.** Every number in a chart or label must already exist in a source doc; the prompt forbids invented values.
- **The producer notes are the review gate.** Before rendering, edit them for consistency of style, terms and arc, not just facts.
- **Verify visuals as well as claims.** List these checks in `PROMPTS.md`.
- **Visual error checkpoint:** wrong or garbled text, invented UI or code, style drift, 3D or photoreal filler where a diagram belongs, an illustration for every scene, wrong diagram direction, and any claim absent from the docs.
