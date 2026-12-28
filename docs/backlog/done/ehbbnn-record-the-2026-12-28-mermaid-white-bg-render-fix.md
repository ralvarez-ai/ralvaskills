---
title: Record the 2026-12-28 mermaid white-bg render fix
priority: p3
section: diagrams
topics:
    - diagrams
    - mermaid
---
Durable state record for the mermaid white-text render fix rolled out
on 2026-12-28.

What: mmdc's default htmlLabels:true emits foreignObject HTML labels
that GitHub's sanitizer drops (labels vanish; the HTML text reads
white-on-white in fallback viewers). Fixed by passing a mktemp config
with {"htmlLabels":false,"flowchart":{"wrappingWidth":100000}} (the
wide wrap disables text-mode word wrap, which otherwise splits words
mid-token and eats spaces at wrap points) and post-baking a white rect
via scripts/bake-diagram-bg.py.

Scope:
- task docs:diagrams boilerplate patched in 80 repos (config file plus
  bake step); the helper is byte-identical everywhere.
- 6 committed SVGs re-rendered and baked: ralvacommerce event-flow;
  automation-labs-coding-agents-benchmarks verifier stage-3 ladders
  (cbmc, nusmv, patches); automation-labs-openevolve-plc agents4plc
  prompt-evolution and wiring-run-dev6 artifacts.
- npx-form tasks patched separately: CAB docs:diagrams and identity
  diagrams:render (both lacked htmlLabels:false; a CAB re-run would
  have regenerated the broken ladders). vtitan skipped: its PNG/WebP
  path rasterizes foreignObject correctly.
- docs-architect 1.6.0 and d2-architect 1.1.0 gained the matching
  rules (anti-scatter, README index, render shape).

Re-verify: task docs:diagrams in any patched repo, then grep the
renders for foreignObject (expect 0), a first-child white rect, and
unwrapped labels (no mid-word splits; row count ~= source label
lines). Full write-up:
docs/changes/2026-12-28-mermaid-white-background.md.

Unrelated pending items gk7jrd (ralvaskills) and mf7yng (openevolve)
track diagram-pipeline promotion work, not this fix; they stay pending.
