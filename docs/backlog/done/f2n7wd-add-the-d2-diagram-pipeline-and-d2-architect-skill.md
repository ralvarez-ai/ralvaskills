---
title: Add the D2 diagram pipeline and the d2-architect skill
priority: p2
section: ralvaskills
topics:
    - tooling
    - docs
---
The registry publish pipeline diagram outgrew inline Mermaid (GitHub does not render `.d2`, and wide Mermaid graphs do not lay out), and the repo had no diagram convention: no source folder, no render task, no rule for when a diagram is Mermaid vs D2.

Add `docs/diagrams/` with the registry-publish pilot (`.d2` + committed `.svg`), `task docs:diagrams` (recursive; d2 required, mmdc optional for `.mmd` exports), the d2-architect skill 1.0.0, and the three-surface rule in `docs/README.md`: inline Mermaid fences for doc pages, standalone `.mmd` for browsable diagrams, D2 + SVG for complex ones.

Done when the push that carries the skill publishes it (`registry:check` reports it ready) and the pilot diagram renders at `docs/diagrams/registry-publish.svg`. Origin: diagram pilot conversation 2026-12-27; change note `changes/2026-12-27-d2-diagrams-pipeline.md`.
