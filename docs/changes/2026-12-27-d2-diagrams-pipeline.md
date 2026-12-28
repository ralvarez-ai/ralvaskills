---
status: done
project: ralvaskills
date: 2026-12-27
related: [guides/registry-flow.md]
---

# D2 diagram pipeline and the d2-architect skill

## Why
Complex diagrams (the registry publish pipeline) outgrew inline Mermaid: GitHub renders
fenced blocks and `.mmd` file views but not `.d2`, and wide Mermaid graphs do not lay out
well. The repo needed one diagram convention with committed sources and rendered artifacts.

## What changed
- `docs/diagrams/` holds diagram sources; the pilot is `registry-publish.d2` (registry
  publish pipeline, ELK layout, vertical swimlanes), rendered to `registry-publish.svg`
  and linked from the top of `guides/registry-flow.md`.
- `task docs:diagrams` renders every `.d2` under `docs/diagrams/` via `d2` (required) and
  every `.mmd` via `mmdc` when installed (optional: GitHub renders `.mmd` file views
  natively). Sources and SVGs are both committed; the task follows any depth, so domain
  subfolders can be added later without touching it.
- `skills/tooling/d2-architect/` (1.0.0) states the conventions: three surfaces (inline
  Mermaid fence, standalone `.mmd`, D2 + SVG), file rules, layout tuning, and the
  `oss.terrastruct.com/d2` stale-mirror trap (install `github.com/d2lang/d2`).
- d2 0.12.1 installed at `~/.local/bin/d2`; provisioning follows in the chezmoi repo
  (`scripts/tools-standalone.sh`, `scripts/tools-upgrade.sh`).

## Impact
Docs-only plus one new skill; no CLI or registry code touched. The skill publishes with
the next push like any other catalogue change.
