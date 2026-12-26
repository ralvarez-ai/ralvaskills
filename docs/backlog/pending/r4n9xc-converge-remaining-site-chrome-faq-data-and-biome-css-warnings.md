---
title: 'Converge remaining site chrome, FAQ data, and Biome CSS warnings'
priority: p3
section: landing
topics:
    - landing
    - reuse
    - css
related:
    - ralvaskills#m4k7p2
    - ralvaskills#9vqfff
    - ui#q4m8vx
---
Follow-ups left after `ralvaskills#m4k7p2`:

- Converge remaining local `site/` copies (`Header`, `Footer`, `Rail`, `Eyebrow`, `useMotion`, `useFilm`, and standalone 275-line `scripts/verify.mjs`) onto `@ralvarez-ts/ui-landing` once `ui#q4m8vx` ships optional motion support.
- Extract the inline `QA` entries from `site/src/sections/Faq.tsx` into `site/src/data/`.
- Resolve or document the 15 non-blocking Biome CSS warnings (`noDescendingSpecificity` and `noImportantStyles`) under `site/src/styles/` (note: Stylelint CSS naming enforcement via `pnpm lint:css` now runs inside `pnpm lint` as of `ralvaskills#v8m4rk`).

Done when the remaining chrome/verify copies converge on `@ralvarez-ts/ui-landing`, `Faq.tsx` reads from `src/data/`, and `pnpm lint` reports zero CSS warnings (or intentional `!important` rules are justified inline).
