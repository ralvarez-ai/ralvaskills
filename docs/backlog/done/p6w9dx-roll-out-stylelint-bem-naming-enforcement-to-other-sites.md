---
title: 'Roll out Stylelint BEM naming enforcement to other sites'
priority: p3
section: ralvaskills
topics:
    - tooling
    - css
related:
    - ralvaskills#v8m4rk
    - ralvaskills#t9w3nx
    - ralvaskills#k8p2vm
---
`ralvaskills/site` now pairs Biome (formatting and general CSS lint) with bare Stylelint (`site/stylelint.config.mjs`) to enforce CSS class, keyframe, and custom-property naming conventions (`ralvaskills#v8m4rk`).

Roll out the same lightweight setup across the other active marketing/docs sites (`ralvafi`, `ralvagym`, `ralvasend`, `ralvapass`, `ralvadocket`, `ralvarez.dev`, `repuestos-edge-site`, `automation-labs-mando`) and active `web/` SPAs wherever custom CSS classes are authored:

- Install bare `stylelint` (no `stylelint-config-standard`, keeping Biome as the sole formatter).
- Add `stylelint.config.mjs` with `selector-class-pattern` (BEM + `is-*`/`has-*`/`sr-only`, blocking legacy single-letter prefixes), a project-namespaced `keyframes-name-pattern`, lowercase kebab-case `custom-property-pattern`, and `selector-max-id: 0`.
- Wire `lint:css` into each package's `lint` script and add `*.mjs` to `biome.json`.

Done when each target site with custom CSS classes runs Stylelint inside `lint` with zero errors (or documents intentional exceptions).

Audit findings (2026-12-26):
- Cleanest adopters: `ralvafi`, `ralvasend`, `ralvapass`, `ralvagym` (0 non-BEM, 0 `#id`; rename un-prefixed keyframes to `fi-`, `rs-`, `rp-`, `rg-`).
- Needs small cleanup first: `ralvadocket` (6 `#id` selectors, 33 non-token hexes, `ui-landing` `0.4.2`), `ralvarez.dev` (rename `t-label`; `fx-*` keyframes already prefixed), `repuestos-edge-site` (27 non-token hexes; `re-*` keyframes already prefixed).
- Optional docs-only site: `automation-labs-mando/site` (1 CSS file, 8 classes, 26 non-token hexes; Starlight docs, no item-layout `project.md`).
- Also spotted em dashes in `<title>` tags in `ralvapass/site`, `ralvasend/site`, and `repuestos-edge-site`.

Progress (2026-12-26):
- P1 rollouts completed: `ralvafi/site` (`ralvafi#p8k3vt`, `fi-*` keyframes), `ralvasend/site` (`ralvasend#t4v8bm`, `rs-*` keyframes, em dash removed from `<title>`), and `ralvapass/site` (`ralvapass#q5r9wk`, `rp-*` keyframes, em dash removed from `<title>`) now run bare `stylelint@^18.3.0` inside `pnpm lint` alongside Biome (`*.mjs` included) with 0 errors and 0 warnings.
- All four P0/P1 sites (`ralvaskills`, `ralvafi`, `ralvasend`, `ralvapass`) also adopted `@ralvarez-ts/tokens@0.2.0` and `@ralvarez-ts/ui-landing@0.6.0` (dropping duplicate local motion/tag/wire helpers), and `ralvafi/site` completed follow-ups `ralvafi#1yqqkf` (native Android Ink & Paper Touch specimen) and `ralvafi#5m9jw9` (cross-island live ledger sync and motion choreography).
- Remaining sites: `ralvagym/site` (`ralvagym#m7n4cx`), `ralvadocket/site` (`ralvadocket#w6z2hn`), `ralvarez.dev` (`ralvarez.dev#y3c7gp`), `repuestos-edge-site` (`repuestos-edge-site#j9d5fq`), optional `automation-labs-mando/site`, and active `web/` SPAs.

Done (2026-12-26): Bare `stylelint@^18.3.0` (`selector-class-pattern` BEM + `is-*`/`has-*`/`sr-only`, namespaced `keyframes-name-pattern`, lowercase kebab `custom-property-pattern`, `selector-max-id: 0`, Biome as sole formatter, `lint:css` wired into `lint`) is now live across:
- Marketing/docs sites (9): `ralvaskills/site`, `ralvafi/site` (`fi-*`), `ralvasend/site` (`rs-*`), `ralvapass/site` (`rp-*`), `ralvagym/site` (`rg-*`), `ralvadocket/site` (`rd-*`), `ralvarez.dev` (`fx-*`, `.t-label` -> `.type-label`), `repuestos-edge-site` (`re-*`, `@theme static` token dedupe, `|` title, illustrative `VinPreview`), and `automation-labs-mando/site` (`mando-*`, Starlight docs).
- Active `web/` SPAs (5): `ralvadocket/web` (`rd-*`, 5 single-letter classes renamed to BEM; 107/107 tests), `ralvasend/web` (`nt-*|rs-*`, `#root` -> `.rs-root`; 202/202 tests), `ralvapass/web` (`rp-*`, `#root` -> `.rp-root`, `signin-*` -> `rp-signin-*`; 149/149 tests), `ralvafi/web` (`fi-*`, `#root` -> `.fi-root`, 9 keyframes prefixed; 1330/1330 tests; pre-existing Biome format diffs remain untouched in `.vitest/json/output.json` and `pnpm-workspace.yaml`), and `ralvagym/web` (`rg-*`, `#app`/`#tip`/`#session` CSS replaced with classes preserving DOM IDs, `t-row`/`t-name`/`t-title` -> `transcript__*`, 3 keyframes prefixed; 211/211 tests).
- Documented intentional exceptions: `ralvafi/web/src/styles/main.css` uses targeted `stylelint-disable` comments around 8 Tailwind v4 utility selector overrides (`.w-5`, `.md\:hidden`, `.sm\:grid-cols-2/3`); `ralvagym/web/stylelint.config.mjs` ignores `src/stories/generated/**` and `src/stories/labs/**` (plus `demo-dist/**`, `demo-kit/**`).
