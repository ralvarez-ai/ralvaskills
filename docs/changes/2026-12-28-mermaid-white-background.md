---
status: done
project: ralvaskills
date: 2026-12-28
related: [changes/2026-12-27-d2-diagrams-pipeline.md]
---

# Mermaid white-background render fix

## Why
The 2026-12-27 diagram review (`~/Downloads/diagrams-review/`, 1061 renders) found six committed
Mermaid SVGs whose labels vanished: mmdc's default `htmlLabels:true` emits `<foreignObject>` HTML
labels, and consumers that do not execute foreignObject — GitHub's SVG sanitizer included — drop
them; the same HTML carries text that reads white-on-white in viewers that fall back to it.

## What changed
- `task docs:diagrams` passes mmdc a `mktemp` config with
  `{"htmlLabels":false,"flowchart":{"wrappingWidth":100000}}` (mmdc 12.x reads the flags only from
  a file) and runs every render through `scripts/bake-diagram-bg.py`, which string-inserts a white
  `<rect>` from the viewBox right after the `<svg>` open tag (idempotent; never rewrites through
  ElementTree, which would add `ns0:` prefixes).
- `wrappingWidth:100000` disables text-mode word wrap. `htmlLabels:false` switches mermaid to
  plain-text mode, which wraps node labels at the ~200px default — the HTML mode it replaces was
  `white-space:nowrap` and never wrapped. The default split long words mid-token
  (`AGENTS4PLC_TASKS` → `AGENTS4PLC_TASK` + `S`) and consumed the spaces at wrap points; the wide
  wrap restores the old one-line-per-source-line layout exactly (verified: row counts match the
  pre-fix SVGs).
- The six affected committed SVGs (ralvacommerce `event-flow`; the verifier stage-3 ladders in
  automation-labs-coding-agents-benchmarks; the agents4plc prompt-evolution and wiring-run
  artifacts in automation-labs-openevolve-plc) were re-rendered and baked; output verified:
  0 foreignObject, first child a white rect, real `<text>` labels.
- The same task-boilerplate patch rolled out to the 79 other repos carrying it; vtitan (PNG/WebP
  via Chromium rasterizes foreignObject correctly) needed nothing, and the npx-form tasks in
  automation-labs-coding-agents-benchmarks (`docs:diagrams`) and identity (`diagrams:render`)
  were patched separately.
- `docs-architect` 1.6.0 gains the anti-scatter rule (reviews live in the owning repo's
  `docs/reviews/`, never in `/tmp` or `~/Downloads`); `d2-architect` 1.1.0 gains the README index
  rule and the synced render shape.

## Impact
Docs and task-pipeline only; no CLI or registry code touched. The skills publish with the next
push like any other catalogue change. The `~/Downloads/diagrams-review/` mirror was refreshed:
five stale SVGs replaced, the ralvacommerce `docs/diagrams/` pair added, INDEX.md updated. The
first mirror pass used the wrap-prone config and broke labels the same way the ladders had; all
940 non-vendored mirror SVGs were re-rendered with the wrap-free config afterwards.
