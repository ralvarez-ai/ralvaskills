---
title: 'Add Level-2 site interactive centerpieces and Stylelint BEM enforcement'
priority: p2
section: landing
topics:
    - landing
    - motion
    - css
    - tooling
related:
    - ralvaskills#8x4nrf
    - ralvaskills#m4k7p2
    - ralvaskills#6hpn3w
    - ralvaskills#h0ndea
---
Push the `ralvaskills` landing page (`site/`) beyond the initial Motion adoption (`ralvaskills#8x4nrf`) with five interactive centerpieces and add CSS naming-convention linting alongside Biome.

## Completed (2026-12-26)

- **Hero blueprint circuitry & multi-stack playground:** Added `site/src/components/ui/BlueprintCircuit.tsx` (orthogonal SVG grid traces with `pathLength={1}`, clear of the `01` rail tick, paused/hidden on reduced motion), `site/src/components/ui/Magnetic.tsx` (fine-pointer spring pull on CTAs), tighter desktop Hero layout (single-line headline, inline CTA + metrics bar, all 3 calls starting above the `1440×800` fold), live JSON-RPC `stdio` wire ticker, and a 4-stack switcher (`Go + Docker CLI` real capture default + `Next.js + Postgres`, `Python + FastAPI + gRPC`, `ROS 2 + Docker` sample stacks with real latest versions from `catalog.json`) propagating live into `#writes` (`Manifest.tsx`, using `replaceChildren` rather than `innerHTML`).
- **1→3→10 coding-clients symlink fan-out visualizer:** Added `site/src/components/ClientFanOut.tsx` inside `#files` backed by `CLIENT_HUBS` and `CODING_CLIENTS` verified against `internal/tool/*.go` and `README.md`, with live cubic Bezier links from `~/.config/rsk/cache/<skill>` through `.claude/skills/`, `.opencode/skills/`, and `.agents/skills/` into all 10 interactive client nodes and a spec ledger showing exact MCP config paths, global dirs, commands, and permission tiers.
- **Dynamic SVG Bezier wire connectors:** Added `site/src/components/ui/BezierWireOverlay.tsx` (`measureWire` + `ResizeObserver` + `<animateMotion>` pulse) wired into `Signals.tsx` (linking active table rows to both matching JSON blocks) and `ThisRepo.tsx` (linking `rsk.mod` lines to `rsk.lock` rows).
- **Specular instrument chassis & mechanical odometer:** Added `useSpecularSurface` (`site/src/lib/motion.ts`) applying cursor-tracking 1px specular border highlights (`mask-composite: exclude`) and subtle fine-pointer 3D tilt to the Hero stage, `Trade.tsx` cards, and the Skill Spec Inspector; upgraded `AnimatedNumber.tsx` into a mechanical vertical-drum odometer (exact plain integer on SSR and reduced motion).
- **Catalogue command center:** Upgraded `ReleaseSparkline.tsx` with an animated SVG area gradient + curve, HTML-positioned crosshair/beacon, and accessible `<input type="range">` scrubber; updated `Catalogue.tsx` with instant search (`/` shortcut, `Escape` clear, derived skill-count placeholder, empty-state recovery + inline personal-skills shortcut), hover bundle-mate peer highlighting (`.is-peer`), and `scroll-margin-top: 84px` for sticky-header clearance.
- **Stylelint CSS naming enforcement:** Installed bare `stylelint` (`18.3.0`) in `site/`, added `site/stylelint.config.mjs` enforcing BEM + `is-*`/`has-*`/`sr-only` `selector-class-pattern` (rejecting single-letter legacy prefixes), `rsk-*` `keyframes-name-pattern`, lowercase kebab-case `custom-property-pattern`, and `selector-max-id: 0`; renamed `@keyframes k-blink` → `rsk-blink` (`motion.css`), replaced `#catalogue .filter-count` → `.catalogue__top .filter-count` (`combined.css`), included `*.mjs` in `site/biome.json`, and wired `lint:css` into `site/package.json`'s `lint` script.
- **Measured bundle cost:** `motionFeatures` (`domMax`) `111.68 kB` / `38.72 kB` gz; entry `435.80 kB` / `130.47 kB` gz; CSS `98.94 kB` / `17.44 kB` gz; prerendered `92.2 KB` HTML.
- **Verification:** `pnpm --dir site run lint` (Biome 0 errors, 15 non-blocking CSS warnings; Stylelint 0 errors), `typecheck` (0 errors), and `build` (0 chunk warnings); Playwright + axe interactive smoke suite clean (`70/70` checks across light/dark, zero console/page errors); `verify.mjs` mirror on port `4329` (`ALL CLEAN`: CSP hash, 12 axe/overflow/WIRED/reveal/count runs, 4 film runs including `pinned = ["go-architect"]`, 2 current-section checks, 3 JS-off runs; port `4321` was externally occupied); visual screenshot inspection at `1440×800` and `390×844` in light and dark themes.
- **Follow-ups:** Estate-wide Stylelint rollout tracked in `ralvaskills#p6w9dx`; remaining client-data generation and cross-browser verification updated in `ralvaskills#6hpn3w` and `ralvaskills#h0ndea`.
