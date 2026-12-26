# landing-page-designer reference

Lookup material moved out of SKILL.md.

## Traps (SKILL.md section 9; each cost time once)

- CSS specificity: `img.sl` ties `.crop img` at `(0,1,1)`, so later product CSS still wins; raise theme-switch specificity (e.g. `[data-theme="dark"] img.sl`, `(0,2,1)`) or use explicit `@layer` ordering.
- Measuring a hidden element gives 0 (lens, zoom): show, then measure.
- Opacity-dimmed inactive steps fail contrast: emphasise with border/background instead.
- `role="list"` needs `listitem` children; section titles must not jump from `h1` to `h3`.
- Glow/mesh backgrounds need full-bleed, a mask, and `body{overflow-x:clip}`.
- An unbreakable `<code>` in a grid cell causes horizontal scroll at 390; a scrollable `pre` fails `scrollable-region-focusable` (give it `tabindex="0"`, `role="region"` and a unique label, or use `pre-wrap`).
- Generic class names collide across shared and product CSS (`.tl`, `.copy`): namespace family classes.
- `cqw` resolves against an ancestor container, never the element itself.
- An `aria-label` that differs from visible text breaks label-in-name; put extra context in an `.sr` span.
- A Python template string missing its `f` prefix leaks `{label}` into the accessible name: grep the output.
- `loading="lazy"` images stay blank in full-page screenshots taken without scrolling first; scroll the page before both motion and reduced-motion captures.
- Pages assembled by extraction do not update when a source changes until the assembler is re-run.
- Using one `active` state cleared on `pointerleave` cancels click selections after hover; keep `selected` and `hovered` separate (`const active = hovered ?? selected`).
- Scrolled-to anchors or filter pills tucked beneath a sticky header fail WCAG 2.5.8 `target-size` in axe; set `scroll-margin-top` to clear the header height plus breathing room.
- Skinny clickable bar buttons in a sparkline fail `target-size` at 320-390 px; render bars as `aria-hidden="true"` visual strips paired with an accessible `<input type="range">` scrubber.
- Placing SVG `<circle>` dots inside a `preserveAspectRatio="none"` SVG stretches them into ovals; position crosshairs and circular beacons with HTML/CSS percentages over the chart instead.
- Rewriting dynamic code snippets with `innerHTML` risks stale caches or XSS; use React state or DOM `replaceChildren` with safe `textContent` nodes.
- Single-letter legacy class prefixes (`k-`, `a-`, `b-`, `c-`) and `#id` style hooks drift across shared and page CSS; enforce BEM + `is-*`/`has-*` state classes and `selector-max-id: 0` with bare Stylelint alongside Biome.

## Files and tools (SKILL.md section 11)

```
<proposals-dir>/<date>/
  HANDOFF.md                  brief for the next session
  <product>/direction-N.html  pages; NOTES.md; fonts/; shots/
  _tools/verify.js            axe x8, overflow, images blocked, JS off
  _tools/family.py            shared shell, tokens, motion kit (film, count, type, onView)
  _tools/build_<product>.py   one generator per product
  _tools/settled.js           screenshot after the film settles
  _tools/standalone.py        viewing-only copy with inlined fonts and captures
  _tools/smoke_<product>.js   interaction smoke tests
```

These `_tools/` helpers are a suggested project-local layout and are not bundled with this skill. If reusing scripts from an earlier session, fix hard-coded `sys.path`/output paths before running. Install current `axe-core` (4.14.x+ or `@axe-core/playwright`) in the project's `node_modules` and serve pages over a local HTTP server (not `file://`, which blocks stylesheet reads axe needs).

## Ship bar (SKILL.md section 8)

What a review of built proposals found, in generic terms. Each line is a check, not an anecdote.

- **Final hero state in the HTML.** A hero that types its h1 character by character and fills its artefact after first paint measured 2.3 s desktop LCP. The accessible name read once, so the cost was motion on the LCP element, not a double read. Render the settled hero as plain HTML and let motion enhance it.
- **Performance budgets.** LCP at most 1.5 s and CLS at most 0.1, measured on the built page in Chromium, desktop and 390 px, light and dark. A landing that is otherwise clean can still blow the budget on one late element.
- **Mobile section nav.** Under 900 px the section links were unreachable on two of five landings (one showed only logo, theme and CTA). Either keep a compact nav or a menu, and test it at 390 px.
- **Share metadata and links.** Every page carries `og:image`, `og:title` and `twitter:card`; relative or missing values mean the deploy forgot `SITE_URL`. Run a link check over the rendered page, not just a visual pass.
- **Claims bound to code.** Counts, tool names and field lists in the copy must be re-read from code; a documented count drifts from the real one.
- **One hue per product.** Sibling products can pick accents a hue apart and read as the same product. Choose per product, and record the decision instead of letting each round re-pick it.
- **Number only sequences.** Eyebrows and numbered sections on non-sequential content are the templated tell. Keep a number where it is a real step or status; fold the rest into the heading.
- **Interactive proof devices.** On shipped sites, prefer product-authentic interactivity (scenario switcher propagating into downstream artifacts, live wire ticker, 1-to-N fan-out schematic, measured cross-panel Bezier wires, `/` searchable catalogue with `Escape` clear and peer highlight, interactive capability/tech-to-work matrix with decoupled `hovered ?? selected` highlights, and section controls coupled to embedded canvases) over static feature-card grids. Label every real capture `real` and every illustrative scenario `sample`.
- **Multi-project and portfolio landings.** Separate flagship deep-dives (with live interactive scenes or diagrams) from a scannable, filterable index of secondary apps, sites, or tools; keep private or unlaunched items explicitly separated without broken or unverified repo links; back every claimed skill with real shipped artifacts or verified setup facts.
- **Zero-runtime static JS budget.** On framework-free Astro/HTML landings with Canvas 2D scenes, measure gzipped JS per route (target `<= 30 KB` on interactive hero routes, `<= 5 KB` on content routes) and verify full readability with JS disabled.
