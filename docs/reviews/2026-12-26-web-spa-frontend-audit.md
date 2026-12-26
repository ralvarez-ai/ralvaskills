---
status: done
project: ralvaskills
date: 2026-12-26
related:
  - backlog/done/k8p2vm-audit-active-web-spa-frontends-for-formatters-tokens-and-reuse.md
---

# Web SPA Frontend Audit (2026-12-26)

Read-only survey extending the 2026-12-26 landing-site audit to active application SPAs under `web/` (plus `repuestos-edge-insiders/web`, `repuestos-edge-site`, and `automation-labs-mando/{frontend,site}`).

## Summary Matrix

| App | Biome (`tailwindDirectives`) | `lint` script | `tsconfig` (`strict` / `erasable` / `verbatim` / `exactOpt`) | `@ralvarez-ts/tokens` | `@ralvarez-ts/ui-*` | CSS hex | TS hex | `enum` |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: |
| `ralvafi/web` | 2.5.3 (`true`) | `biome check .` | `true` / unset / unset / unset (`tsconfig.app.json`) | `^0.1.19` | `ui-admin`, `ui-charts`, `ui-core`, `ui-data`, `ui-finance` | 133 | 87 | 0 |
| `ralvagym/web` | none | none | `true` / unset / `true` / unset (`tsconfig.json`) | `^0.1.19` | `ui-core` | 226 | 289 | 0 |
| `ralvapass/web` | none | none | `true` / unset / unset / `true` (`tsconfig.json`) | `^0.1.19` | `ui-admin`, `ui-admin-runtime`, `ui-auth`, `ui-charts`, `ui-core`, `ui-data` | 40 | 0 | 0 |
| `ralvasend/web` | none | none | `true` / unset / unset / `true` (`tsconfig.json`) | `^0.1.19` | `ui-admin`, `ui-admin-runtime`, `ui-auth`, `ui-charts`, `ui-core`, `ui-data` | 37 | 156 | 0 |
| `ralvadocket/web` | 2.5.3 (`true`) | `biome check .` | `true` / `true` / unset / unset (`tsconfig.app.json`) | `^0.1.19` | `ui-core`, `ui-data` | 7 | 0 | 0 |
| `repuestos-edge-insiders/web` | `^2.6.11` (`true`) | `biome check .` | `true` / unset / `true` / `true` (`tsconfig.app.json`) | `0.1.19` | `ui-charts`, `ui-core`, `ui-data`, `ui-finance` | 103 | 6 | 0 |
| `automation-labs-blackboard/web` | 2.6.9 (no local `biome.json`) | `biome ci` + adoption check | `true` / unset / unset / unset (`tsconfig.app.json`) | none | planttalk-components | 0 | 0 | 0 |
| `automation-labs-mando/frontend` | none | none | `true` / unset / unset / unset (`tsconfig.json`) | none | none | 578 | 151 | 0 |
| `automation-labs-ml-lab` | 2.6.9 (`true`) | `biome check .` | `true` / `true` / `true` / `true` | none | none | 65 | 0 | 0 |
| `wro-fe-2027` | 2.6.9 (`true`) | `biome check .` | `true` / unset / unset / unset | none | none | 37 | 51 | 0 |
| `automation-labs-explainers` | 2.6.9 (`true`) | `biome check .` | `true` / unset / `true` / `true` | none | none | 0 | 0 | 0 |

Notes:
- Zero TypeScript `enum` declarations remain in any surveyed SPA (all use union types or `as const` objects).
- `automation-labs-blackboard/web` inherits Biome config or lacks a package-local `biome.json` despite running `biome ci --diagnostic-level=error .`.
- Hex counts exclude `node_modules` and `*.test.*` files, and strip HTML numeric entities (`&#9650;`).

## Tracked Site Follow-Ups

- **`repuestos-edge-site`**: Clean working tree except `.rsk/SKILLS.md` and `.rsk/rsk.lock`. Uses Biome 2.6.12 (`tailwindDirectives=true`) and all four strict TS flags (`true`). Only 1 `rgba(255,255,255,0.16)` glare highlight remains in `src/components/ui/MotionPrimitives.tsx:124` (0 TS hex literals); 54 CSS hex hits live in stylesheets (likely palette/token definitions since `@ralvarez-ts/tokens` is not used). Ready for `npm run check` whenever prioritized.
- **`automation-labs-mando/site`**: Uses Biome `^2.6.12` (`tailwindDirectives=true`), `lint: "biome check ."`, `format: "biome check --write ."`, `@astrojs/starlight: "^0.42.6"`, `astro: "^7.2.10"`, `sharp: "^0.35.5"`. Note: `site/pnpm-lock.yaml` showed no uncommitted diff; `frontend/pnpm-lock.yaml` and ~20 unrelated files are currently dirty in that repo.

## Recommended Follow-Up Items (Per Repo)

1. **`ralvagym/web`** (highest gap in `ralvarez-apps`): add `@biomejs/biome` + `biome.json` (`css.parser.tailwindDirectives: true`) + `lint` script; enable `erasableSyntaxOnly` and `exactOptionalPropertyTypes`; audit 226 CSS + 289 TS hardcoded hex literals against `@ralvarez-ts/tokens`.
2. **`ralvapass/web`** and **`ralvasend/web`**: add `@biomejs/biome` + `biome.json` (`tailwindDirectives: true`) + `lint` script; enable `erasableSyntaxOnly` and `verbatimModuleSyntax`; replace 156 TS hex literals in `ralvasend/web` with token constants.
3. **`ralvafi/web`**: enable `erasableSyntaxOnly` and `verbatimModuleSyntax` in `tsconfig.app.json`; audit 133 CSS + 87 TS hexes against `@ralvarez-ts/tokens`; upgrade Biome from `2.5.3` to `2.6.x` when convenient.
4. **`ralvadocket/web`**: enable `verbatimModuleSyntax` and `exactOptionalPropertyTypes` in `tsconfig.app.json` (already lowest hex count: 7 CSS, 0 TS).
5. **`repuestos-edge-insiders/web`**: enable `erasableSyntaxOnly` in `tsconfig.app.json`; audit 103 CSS + 6 TS hexes against `@ralvarez-ts/tokens`.
6. **`automation-labs-mando/frontend`**: add Biome + `lint` script; enable `erasableSyntaxOnly`/`verbatimModuleSyntax`/`exactOptionalPropertyTypes`; largest raw hex surface (578 CSS, 151 TS) — prioritize token consolidation.
7. **`automation-labs-blackboard/web`**: verify whether `biome.json` lives at repo root or should be added locally under `web/`.

## Follow-Up Status (2026-12-26)

- **`@ralvarez-ts/tokens@0.2.0`** and **`@ralvarez-ts/ui-landing@0.6.0`**: published to GitHub Packages and adopted across `ralvafi`, `ralvagym`, `ralvapass`, `ralvasend` (`site/` only; `web/package.json` WIP), `ralvadocket`, and `repuestos-edge-insiders` (all pushed).
- **`ralvadocket/web`**: `exactOptionalPropertyTypes` enabled (`a1a9a11`, pushed; 14/14 files, 107/107 tests).
- **`ralvafi/web`**: Biome upgraded `2.5.3 -> 2.6.9` (`6ba12850`, pushed; 716 files clean).
- **Hex audit triage** (`ralvasend/web`, `ralvagym/web`, `ralvafi/web`): triaged clean — no stray hardcoded color hexes in production views. Counts in `ralvasend/web` (156 TS) are in `stories/designHistory/palettes.ts` (plus 2 literal order/invoice numbers `#4821`/`#1077`); in `ralvagym/web` (264 TS, 180 CSS) in `stories/generated/paletteStudy.generated.*` (plus 20 archived story, 12 lab CSS, 2 JSDoc, 5 logo vectors, 2 `THEME_COLOR`, 34 `styles/tokens.css`); in `ralvafi/web` all hexes are centralized in contrast-tuned palette modules (`constants/colors.ts`, `SettingsContext.tsx`, `sectionsData.ts`, `candle.ts`, `finance-tokens.css`, `hybrid.css`). None of those 3 apps currently import `@ralvarez-ts/tokens/roles.css`.
- **Still open**: `automation-labs-mando/frontend` (WIP-gated on `frontend/pnpm-lock.yaml`; Biome + `erasableSyntaxOnly` + hex consolidation).
