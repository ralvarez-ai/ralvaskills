---
title: 'Standardize formatters, CSS linting, and strict TS across all sites'
priority: p2
section: landing
topics:
    - landing
    - tooling
    - css
related:
    - ralvaskills#m4k7p2
    - ralvaskills#r4n9xc
    - ralvaskills#k8p2vm
    - ralvafi#v6r2kp
    - ralvafi#n7k3wp
    - ralvagym#c8m4qz
    - ralvagym#h5t8rm
    - ralvasend#p3x7nb
    - ralvasend#d6y4qn
    - ralvapass#w5n8dr
    - ralvapass#b9x4kt
    - ralvadocket#f2k9ht
    - ralvadocket#j4v6np
    - ralvarez-dev#x3m7kp
    - ui#q4m8vx
---
Estate-wide tracker from the 2026-12-26 survey of all 9 active sites:

- **`ralvarez-ai/ralvaskills/site`** (`ralvaskills#m4k7p2`): enable Biome CSS, format 14 sheets, fix stale `theme-color`, consolidate dark tokens, extract constants, adopt `FamilyMark` + `@ralvarez-ts/ui-landing/prerender`.
- **`ralvarez-apps/ralvafi/site`** (`ralvafi#v6r2kp`): enable Biome CSS formatting and linting.
- **`ralvarez-apps/ralvagym/site`** (`ralvagym#c8m4qz`): enable Biome CSS formatting and linting.
- **`ralvarez-apps/ralvasend/site`** (`ralvasend#p3x7nb`): enable Biome CSS and `erasableSyntaxOnly`.
- **`ralvarez-apps/ralvapass/site`** (`ralvapass#w5n8dr`): enable Biome CSS and `erasableSyntaxOnly`.
- **`ralvarez-apps/ralvadocket/site`** (`ralvadocket#f2k9ht`): enable Biome CSS, `verbatimModuleSyntax`, and `erasableSyntaxOnly`.
- **`repuestos-edge/repuestos-edge-site`**: add `erasableSyntaxOnly` in `tsconfig.json` (Biome CSS already enabled; leave dirty `biome.json` untouched).
- **`ralvarez-studio/automation-labs-mando/site`**: add `@biomejs/biome`, `biome.json` with CSS support, and `lint`/`format` scripts (leave dirty `AGENTS.md` untouched).
- **`ralvarezdev/ralvarez.dev`**: already enables Biome CSS and `erasableSyntaxOnly` (no change needed).

Done when each site either passes its formatter/lint/typecheck/build checks or documents the exact pre-existing WIP blocker.

## Outcomes (2026-12-26)

| Site | Status | Notes |
|---|---|---|
| `ralvarez-ai/ralvaskills/site` | Done (`ralvaskills#m4k7p2`) | Biome CSS, 14 sheets formatted, stale `theme-color` fixed, dark tokens consolidated, `src/data/site.ts`, `FamilyMark` + `prerender`, `verify.mjs` `ALL CLEAN`, smoke suite `ALL INTERACTIONS CLEAN` |
| `ralvarez-apps/ralvafi/site` | Done (`ralvafi#v6r2kp`) | Biome CSS (0 errors, 4 warnings), `sync-shared.mjs` quotes updated, `tsc` + `vite build` PASS (pre-existing `gen-data` 52 vs 44 MCP tools) |
| `ralvarez-apps/ralvagym/site` | Done (`ralvagym#c8m4qz`) | Biome CSS (0 errors, 2 warnings), `tsc` + `vite build` PASS (pre-existing stale captures `ralvagym#kmapq0`) |
| `ralvarez-apps/ralvasend/site` | Done (`ralvasend#p3x7nb`) | Biome CSS + `erasableSyntaxOnly`, `lint` + `typecheck` + `build` PASS |
| `ralvarez-apps/ralvapass/site` | Done (`ralvapass#w5n8dr`) | Biome CSS + `erasableSyntaxOnly`, `src/` formatted (dirty header WIP untouched), `tsc` + `vite build` PASS (pre-existing `gen-data` 55 vs 56 migrations) |
| `ralvarez-apps/ralvadocket/site` | Done (`ralvadocket#f2k9ht`) | Biome CSS + `!reference` + `verbatimModuleSyntax` + `erasableSyntaxOnly`, `FilmController.ts` updated (dirty `Mark.tsx` untouched), `biome check` + `tsc -b` + `vite build` + `prerender` PASS |
| `repuestos-edge/repuestos-edge-site` | Done | Added `erasableSyntaxOnly: true` to `tsconfig.json` (dirty `biome.json` already enables CSS, untouched); `npm run typecheck` PASS |
| `ralvarez-studio/automation-labs-mando/site` | Done | Installed `@biomejs/biome` `2.6.12`, added `biome.json` (CSS enabled, markdown/SVG excluded) + `lint`/`format` scripts; `lint` + `astro build` PASS (33 pages; note `pnpm` adjusted `astro`/`starlight`/`sharp` lockfile entries to caret ranges) |
| `ralvarezdev/ralvarez.dev` | Already clean | Biome CSS and `erasableSyntaxOnly` already enabled |

Open follow-up: `ui#q4m8vx` remains in `pending/` to decide on promoting the `motion/react` primitives and shared Biome CSS preset into a future `@ralvarez-ts/ui-landing` minor release.

## Follow-up items filed per repo (2026-12-26)

- `ralvaskills#r4n9xc`: remaining local chrome/verify convergence onto `@ralvarez-ts/ui-landing`, `Faq.tsx` data extraction, and 14 Biome CSS warnings.
- `ralvaskills#k8p2vm`: extend the formatter/CSS/TS/token/reuse audit to active `web/` SPAs (plus `repuestos-edge-site` hexes/full check and `mando/site` lockfile review).
- `ralvafi#n7k3wp`: `gen-data.mjs` MCP tool drift (`52` vs `44`), 3 TS hexes, inline constants audit, and 4 CSS warnings.
- `ralvagym#h5t8rm`: adopt `@ralvarez-ts/ui-landing/verify`, inline constants audit, and 2 CSS warnings.
- `ralvasend#d6y4qn`: inline constants audit and full `pnpm check` run.
- `ralvapass#b9x4kt`: `gen-data.mjs` migrations drift (`55` vs `56`), adopt `@ralvarez-ts/ui-landing/verify`, 1 CSS + 2 TS hexes, inline constants audit, and 1 CSS warning.
- `ralvadocket#j4v6np`: upgrade `@ralvarez-ts/ui-landing` (`^0.4.2` -> `^0.5.0`), consolidate `palette.css` onto `@ralvarez-ts/tokens`, and extract `site/src/data/`.
- `ralvarez-dev#x3m7kp`: audit 8 hardcoded hex literals in `src/` TS/Astro files.
