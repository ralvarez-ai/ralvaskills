---
title: 'Standardize site CSS formatting, tokens, constants, and ui-landing reuse'
priority: p2
section: landing
topics:
    - landing
    - tooling
    - css
    - reuse
related:
    - ralvaskills#t9w3nx
    - ralvaskills#8x4nrf
    - ui#q4m8vx
---
Bring `site/` into alignment with the estate's formatting, token, constant, and shared-package standards:

- Enable Biome CSS formatting and linting in `site/biome.json` (remove `"!**/*.css"`, add `css.parser.tailwindDirectives`), format all 14 stylesheets under `site/src/styles/`, and update `site/README.md`.
- Fix the stale Ember `theme-color` hexes (`#f7f2ea` / `#14100c`) in `site/src/lib/useMotion.ts` to match Teal & Sand (`#f6f1e7` / `#0d1514`), and consolidate the duplicated dark Teal & Sand token block between `.section[data-tone="ink"]` (`tokens.css`) and `.surface-terminal` (`terminal.css`).
- Extract inline UI config/copy constants (`THEME_COLORS`, `NAV_ITEMS`, `PAGE_SECTIONS`, `HERO_STEPS`, `MANIFEST_STEPS`, `UNTOUCHED_FILES`, `NEW_FILES`, `INSTALL_FILES`, `FILE_PHASE_OPTIONS`, `TOOL_ANNOTATIONS`, `TOOL_TIER_OPTIONS`) into `site/src/data/site.ts`.
- Adopt safe `@ralvarez-ts/ui-landing` exports (`FamilyMark` and `@ralvarez-ts/ui-landing/prerender`), keeping the `motion/react`-enhanced `Header`, `Rail`, `Eyebrow`, `useMotion`, and `useFilm` local until promoted (`ui#q4m8vx`).

Done when `pnpm lint`, `pnpm typecheck`, `pnpm build`, `site/scripts/verify.mjs` (`ALL CLEAN`), and the interactive Playwright smoke suite pass.

## Completed (2026-12-26)

- Enabled Biome CSS formatting and linting in `site/biome.json` (`css.parser.tailwindDirectives: true`), formatted all 14 stylesheets, and updated `site/README.md`.
- Fixed stale Ember `theme-color` hexes (`#f7f2ea` / `#14100c` -> `#f6f1e7` / `#0d1514`) via `site/src/data/site.ts`.
- Consolidated dark Teal & Sand tokens into `.section[data-tone="ink"], .surface-terminal` in `site/src/styles/tokens.css` and simplified `site/src/styles/terminal.css` and `site/src/styles/controls.css`.
- Extracted inline UI config/copy constants (`THEME_COLORS`, `NAV_ITEMS`, `PAGE_SECTIONS`, `HERO_STEPS`, `MANIFEST_STEPS`, `UNTOUCHED_FILES`, `NEW_FILES`, `INSTALL_FILES`, `FILE_PHASE_OPTIONS`, `TOOL_ANNOTATIONS`, `TOOL_TIER_OPTIONS`) into `site/src/data/site.ts`.
- Adopted `FamilyMark` and `@ralvarez-ts/ui-landing/prerender` (removed local `FamilyMark.tsx`).
- Verified: `pnpm lint` (0 errors, 14 CSS warnings), `pnpm typecheck`, `pnpm build` (clean; `motionFeatures` split out; 79.4 KB prerendered), `site/scripts/verify.mjs` (`ALL CLEAN`), and interactive Playwright + axe smoke suite (`ALL INTERACTIONS CLEAN`).
