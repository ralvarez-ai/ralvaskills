---
status: done
project: ralvaskills
date: 2026-12-28
related: [changes/2026-12-28-mermaid-white-background.md]
---

# Mermaid label whitespace preservation

## Why
After the white-background fix, the diagrams-review mirror still showed collapsed labels in
non-browser viewers (`Buyorder1buyingplatform...`): mermaid's text-mode flowchart labels split
every word into its own `<tspan>` carrying a leading space, and librsvg — the renderer behind
most Linux image viewers (gdk-pixbuf, `xdg-open`) — trims leading whitespace in tspans unless the
root `<svg>` carries `xml:space="preserve"`. Browsers (Chromium, Firefox) keep the spaces, which
is why DOM probes of the same files looked clean. Verified by pixel measurement: librsvg 2.62.4
renders `<tspan>Buy</tspan><tspan> order</tspan>` identically to `<tspan>Buy</tspan><tspan>order</tspan>`;
with `xml:space="preserve"` the space renders (7 word runs instead of 1). Mermaid's own gitGraph
renderer emits `xml:space="preserve"` natively; the text-mode flowchart renderer does not.

## What changed
- `scripts/bake-diagram-bg.py` now also string-inserts `xml:space="preserve"` into the root `<svg>`
  open tag, before the white rect (idempotent; output is byte-identical to the manual fix).
- Fixed in place, no re-render: the 760 flowchart text-mode SVGs in the mirror (sequence, d2 and
  gitGraph renders need no change — sequence labels are single text nodes, not word tspans) and
  the six committed SVGs (ralvacommerce `event-flow`; the three verifier stage-3 ladders in
  automation-labs-coding-agents-benchmarks; the agents4plc prompt-evolution and wiring-run
  artifacts in automation-labs-openevolve-plc), the latter amended into their existing
  render-fix commits.
- The script update rolled out to the three repos carrying a copy; the skill recipes call the
  script by path, so they inherit the fix without edits.

## Impact
Rendering pipeline only. `~/Downloads/diagrams-review/` now renders correctly in librsvg-based
viewers; browser rendering is unchanged (mermaid emits no whitespace between text tags, so
`preserve` cannot introduce stray spaces).
