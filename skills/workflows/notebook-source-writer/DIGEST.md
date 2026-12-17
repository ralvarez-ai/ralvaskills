# Notebook Source Writer digest

Turns a repo into a small corpus of grounded Markdown sources that Gemini Notebook (NotebookLM) can turn into a video or audio overview.

## Always-on rules

- One doc, one idea (one pipeline, subsystem, concept or decision). Split when a doc needs "and also".
- Every doc stands alone: name the subject instead of "this" or "as shown above".
- Ground every claim: `path:line` in backticks for code, a doc path for docs, a command for measured results.
- Label claims: OBSERVED, DESIGNED, INFERRED or ILLUSTRATION. Report code and docs that disagree.
- Never invent numbers, benchmarks, command output or tests. Say "not run" when not run.
- Each doc: Why it matters, Glossary, How it works (or The pipeline), Non-obvious details, A worked example, What we did not verify, Recap.
- Define terms before use; explain why before how; show only decisive code excerpts (15 lines max).
- Give each doc an arc: hook, mechanism, twist, consequence, recap sentence a narrator can say aloud.
- Output under `docs/learning/<slug>/`: `00-overview.md` plus numbered docs, and `PROMPTS.md` (upload order, video/audio prompts, questions, verification checks).
- Default the video overview to the Cinematic format; put the look in the Cinematic steering prompt, because the Visual Style selector (Classic, Whiteboard, Watercolor, Retro Print, Heritage, Paper-craft, Kawaii, Anime, Auto-select, Custom) applies only to Explainer.
- Describe one visual world (medium, palette, lighting, motion, text, what to avoid); never expect a style name to act as a style switch in Cinematic.
- Edit the draft producer notes before generating: check citations, grounded numbers, the arc, defined terms and one consistent visual style.
- Verify visuals after rendering: garbled labels, invented UI or code, style drift, wrong diagram direction, invented chart values.
- Steer images, diagrams, on-screen text and charts with one concrete prompt sentence each plus source prose; prompt requests are best-effort, not a per-scene editor.
- Never upload `PROMPTS.md`, README dumps or code files to NotebookLM; upload only the corpus docs.
- Strip secrets, credentials, customer data and internal URLs from sources; NotebookLM is a cloud service.
- Interview first: audience, scope and pinned commit, topics, depth, language, output location, NotebookLM output.
- Verify before handover: run `scripts/check_corpus.py <dir> --repo .`, spot-check refs, read one doc aloud.

## Hard constraints

- Never describe planned behavior as built; label it DESIGNED.
- Never write the video script or scene plan into a source doc.
- Never let a table or diagram stand without prose that explains it.
- Never name private projects or data in a publishable corpus.

Invoke the full skill when: building or updating a NotebookLM/Gemini Notebook source corpus from a repository, writing learning Markdown about pipelines, code or ideas, or checking such a corpus.

Full guide: invoke the notebook-source-writer skill.
