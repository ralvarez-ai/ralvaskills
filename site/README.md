# rsk landing page

The published page: React 19 + TypeScript + Vite, built as one prerendered
document. It replaced the hand-generated proposals in
`mockups/ui-proposals/2026-11-04/`, which stay as the design record.

## Commands

```bash
pnpm install          # needs NODE_AUTH_TOKEN (packages:read on GitHub Packages)
pnpm dev              # data, then vite on :5173
pnpm build            # tsc, vite build, then prerender dist/index.html
pnpm preview          # serve dist/
pnpm data             # regenerate src/data/catalog.json from the repository
pnpm lint             # Biome: format, imports, recommended rules (a11y included)
pnpm format           # Biome, writing fixes
pnpm check            # lint, then axe + overflow + reveals + films + rail + JS-off against dist/
```

`pnpm dev` and `pnpm build` run `pnpm data` first (predev/prebuild), so the
numbers are never stale.

## Configuration

Copy `.env.example` to `.env` (git-ignored). The build reads these:

| Variable | Required | What |
|---|---|---|
| `VITE_REGISTRY_HOST` | yes | Bare hostname of the skills registry the page names. The prerender and the build fail without it (`src/data/facts.ts`). |
| `SITE_URL` | no | Public origin (`https://<host>`) for the canonical link, `og:url` and `og:image`. `task site:deploy` sets it from `SITE_HOST`; set it directly for another deploy. |
| `SITE_HOST` | no | The bare public hostname that `task site:deploy` turns into `SITE_URL`. Unset means workers.dev only. |

## Layers

```
src/data/        catalog.json (generated) + facts.ts (hand-checked constants)
src/lib/         useFilm (timeline) + useMotion (theme, reveals, counts, scroll)
src/components/  Header, Rail, Footer, Manifest        — page chrome and the device
src/components/ui/  Button, Tag, Panel, Section, Eyebrow, CopyBlock, FilmControl,
                    BrandMark, Wordmark               — the primitives
src/sections/    one component per page section
src/styles/      tokens, reset, layout, chrome, controls, panel, motion,
                 terminal, tradeoff + one sheet per page area
```

| Path | What |
|---|---|
| `src/data/catalog.json` | **Generated**, git-ignored. Skills, domains, bundles, releases, the repo's own `rsk.mod`/lock, the version. |
| `scripts/gen-data.mjs` | Reads `registry/index.json`, `skills/**`, `internal/config/catalog.toml`, `cmd/rsk/setup.go`, `internal/mcp/{tools,resource}.go`, `.rsk/rsk.mod`/`.lock` and the git tag. **Fails** when the skills on disk and the live registry index entries differ (the count is derived, not pinned), or the tree drifts from 15 bundles, 12 `AddCommand`s or the three tool names. |
| `src/data/facts.ts` | Constants that cannot be derived: a real `rsk new` run, a real `project_profile` response, `rsk --help` groups, the quick start, the source list. |
| `scripts/prerender.mjs` | Renders the app to HTML into `dist/index.html` after the build, so the page reads and indexes without JavaScript. `main.tsx` hydrates it. |
| `scripts/verify.mjs` | The gate: axe at 8 combinations, overflow, unfired reveals, unsettled count-ups, JS-off, and a style-wiring check (mono stack, hero mask transition, theme button padding, panel radius) so a pruned or renamed selector cannot silently stop applying. Also runs each film (`#c-film`, `#a-film`): it must start on scroll, hide steps while playing and end fully revealed. |
| `scripts/compare.mjs`, `compare-film.mjs`, `compare-behaviour.mjs`, `compare-states.mjs` (+ `compare-diff.py`, `compare-states.py`) | Parity against `mockups/ui-proposals/2026-11-04/direction-4-combined.html`. `MOCK=palette-ember-duo.html` points them at the proposal the page now follows (the default is the original combined page, whose palette the page no longer has). `compare.mjs` captures both pages full-page with a per-element style dump (`WIDTHS=… THEMES=… WEB_URL=…` override the matrix) and waits for films and reveals to finish so two runs agree; `compare-diff.py` diffs per section. `compare-film.mjs` samples the films at fixed times, `compare-behaviour.mjs` drives filter, rail, theme, count-ups, progress and copy, `compare-states.mjs` captures rest, hover, focus and open states of buttons, chips, FAQ, nav and copy, and `compare-states.py` diffs them. Stills alone missed two dead films and a missing rail, so run them all, and diff at a strict threshold (about 2 levels): a loose one hid a tinted section. |

## Conventions

- **Tokens are semantic, styles read them.** `tokens.css` imports
  `@ralvarez-ts/tokens` and declares the page's roles on top: `--surface-page`,
  `--surface-raised`, `--surface-sunken`, `--text-strong`, `--text-muted`,
  `--text-accent`, `--border-subtle`, `--border-control`, `--status-ok|warn|danger|info`,
  `--human` (the colour of "you"; `--status-warn` is for what writes),
  `--radius-control|panel`, `--space-1..9`, `--duration-1..4`. A component never
  hard-codes a hex or a px radius.
- **Variants are data attributes**, not modifier class strings: `Button` takes
  `variant="primary|ghost"`, `Tag` takes `tone`, `Section` takes
  `tone="paper|sunken|ink"`. CSS reads `[data-variant]`, `[data-tone]`.
- **Class names name roles**: `manifest-file__line`, `call__message--request`,
  `agent-hero__line`, `filter__chip`. The old `k-`/`a-`/`b-`/`c-` prefixes came
  from the proposals' directions and said nothing about the page.
- **State classes are `is-*`** (`is-visible`, `is-filming`, `is-pending`,
  `is-match`), so a grep for `is-` finds everything JavaScript can toggle.
- **Biome owns style** (`biome.json`): two spaces, single quotes in code, double in JSX,
  width 120; CSS is excluded on purpose, the sheets are compact and checked against the
  prerendered HTML. A suppression needs a reason, and a repeated one becomes a component:
  `CodeRegion` holds the one allowed exception for a focusable, scrollable `<pre>`.
- **One sheet per component**, imported from `styles/index.css` in cascade order.
  Rules whose classes the prerendered page never uses are dropped; `verify.mjs`
  fails if a reveal never fires, which is how a missing rule surfaces.

## Decisions worth knowing

- **Tailwind is a build tool here, not a styling system.** The package's
  `@theme static` block only becomes real CSS variables when Tailwind's plugin
  compiles it. Without it the status roles (`--status-warn`, …) are undefined and
  `var()` falls back to nothing. Only `tailwindcss/theme.css` is imported; no
  utilities, no preflight.
- **`ui-core` is deliberately absent.** Its components are console-shaped
  (Card/Section with headers and control heights) and bringing it in means
  preflight over a bespoke art direction. Its conventions (tokens, variants,
  focus states) are followed by hand.
- **Sharp's geometry is overridden.** The package's sharp layer squares every
  corner; the page restores 4/6 px like the sibling landing pages.
- **The data step is the honesty mechanism.** Everything derivable is generated
  and asserted; everything hand-entered is marked `real run` / `real` / `sample`
  on the page.
