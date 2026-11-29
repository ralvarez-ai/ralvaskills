---
status: done
project: ralvaskills
date: 2026-11-29
related: []
---

# Frontend stack review: site/

Scope: the landing page in `site/` against the frontend baseline from the 2026-11-29 cross-project stack survey. The
survey grouped it with the five product landing sites and asked one question: if it ships as a client-only SPA,
prerender it. Checked against the working tree.

## Findings

- No deviations. The site is already prerendered: `"build"` in `site/package.json` runs `node scripts/prerender.mjs`
  after `vite build`, which renders `App` with `renderToString` into `dist/index.html`, and `site/src/main.tsx:13`
  hydrates it (`hydrateRoot`). Biome lints it (`"lint": "biome check ."`), `site/tsconfig.json` sets `strict` and
  `noUncheckedIndexedAccess`, and `site/scripts/verify.mjs` runs axe-core at 390 and 1440 px.

## Corrections to the survey

- The prerender check is already done (above); no item.
- The survey's matrix lists `ui-landing` for this site. `site/package.json` depends only on `@ralvarez-ts/tokens`;
  `ui-landing` applies to the five product landing sites, not this one.

## Follow-ups

- None.
