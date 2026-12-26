---
title: 'Audit active web/ SPA frontends for formatters, tokens, and reuse'
priority: p2
section: ralvaskills
topics:
    - tooling
    - css
    - reuse
related:
    - ralvaskills#t9w3nx
---
Extend the 2026-12-26 site tooling/CSS/constants/reuse audit beyond the 9 marketing/docs sites to the application SPAs under `web/` (`ralvafi`, `ralvagym`, `ralvapass`, `ralvasend`, `ralvadocket`, `repuestos-edge-insiders`, and other active frontends):

- Verify Biome CSS formatting and linting (`css.parser.tailwindDirectives: true`).
- Verify strict TypeScript flags (`erasableSyntaxOnly`, `verbatimModuleSyntax`).
- Audit hardcoded hex literals vs `@ralvarez-ts/tokens`, inline constants/enums extraction, and `@ralvarez-ts/ui-*` component reuse.

Also track two remaining minor site follow-ups without their own repo item-layout backlogs:
- `repuestos-edge-site`: clean the remaining 1 CSS + 1 TS hardcoded hex and run full `npm run check` once pre-existing dirty WIP clears.
- `automation-labs-mando/site`: review the `pnpm` lockfile alignment (`@astrojs/starlight`, `astro`, `sharp` aligned to `package.json` caret ranges when `@biomejs/biome` was installed).

Done when every active `web/` SPA is surveyed and any gaps are filed in each repo's backlog or resolved.

Done (2026-12-26):
- Surveyed all active `web/` SPAs (`ralvafi`, `ralvagym`, `ralvapass`, `ralvasend`, `ralvadocket`, `repuestos-edge-insiders`, `automation-labs-blackboard`, `automation-labs-mando/frontend`) plus related Vite/React repos, `repuestos-edge-site`, and `automation-labs-mando/site`.
- Recorded the full matrix (Biome/`tailwindDirectives`, strict TS flags, `@ralvarez-ts/tokens`, `@ralvarez-ts/ui-*`, CSS/TS hex counts, `enum` count) and prioritized follow-up list in `docs/reviews/2026-12-26-web-spa-frontend-audit.md`.
