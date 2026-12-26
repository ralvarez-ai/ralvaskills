# landing-page-designer digest

Designs code-grounded landing pages: one memorable device, hero film, interactive proof, verification bar.

## Always-on rules

- Proposals go under `<proposals-dir>/<date>/<product>/`; do not refactor shipping app code.
- Do not commit or push unless the owner says so.
- Research first: code-verified facts table (claim, value, source file); verify counts/names.
- Flag inconsistencies in NOTES.md; never fix silently. Label sample data on the page.
- Bar: a stranger gets what, who and why in five seconds; one product-only device; concrete claims; real pixels over illustration; state the trade-off.
- Keep each product's own mark, accent and tokens in both themes. Fonts: only the product's own, as woff2.
- Pick a personality before layout. Avoid the default skeleton (eyebrow, h1, lede, two buttons, trust list, glow).
- Hero film: 4-8 s, plays once, settles on a static final state that is plain HTML. Visible Pause/Replay. Plot only real behaviour.
- Motion: content visible by default. Opacity only in one-shot reveals. Scroll-linked effects animate transform, clip-path or stroke only.
- Motion lib: CSS/WAAPI default; vanilla lib in proposals (counted in 200 KB, no CDN); `motion/react` (`LazyMotion` async `domMax`) in shipped React builds.
- Interactive proof: scenario hero + ticker, 1-to-N ledger, Bezier wires, specular rim, odometer, `/` catalogue + `Escape` inspector, tech-to-work matrix, coupled canvas, `html[data-vt="local"]` filters.
- Static JS budget: `<= 30 KB` gz hero (`<= 5 KB` static), JS-off parity, Canvas 2D (DPR <= 2, auto-pause, `?freeze`).
- State/a11y: `hovered ?? selected`; `scroll-margin-top` clears sticky headers; no `opacity < 1` on settled text; `replaceChildren` over `innerHTML`.
- Captures: from the running product only, cropped with intent, both themes, separate phone crops. Crop out stale branding.
- Work in rounds: 3 small directions per product, owner feedback, one recommendation with its reason.
- Hero: the final state is in the HTML. Motion enhances it; never type the h1 or fill the hero late (that is the LCP element).
- Budgets on the built page: LCP at most 1.5 s, CLS at most 0.1, and a section nav reachable under 900 px.
- Share tags complete (og:image, og:title, twitter:card) and every link checked, not just rendered.
- One hue per product; claims bound to code; number sections only when they are a real sequence.

## Hard constraints

- Forbidden: stock photos, purple gradients, grey-card bento grids, invented stats/testimonials/metrics.
- Proposals: self-contained HTML, inline CSS/SVG, no CDN, under 200 KB excl. captures (incl. optional motion lib).
- Light/dark `data-theme` toggle; one h1, skip link, focus-visible, 44 px targets.
- Gate: axe x8 over HTTP (390/1440, light/dark, motion/reduced) 0 violations; parser + smoke tests; review shots.
- State gaps: screen readers, Safari/Firefox, real devices, user testing.

Invoke when: proposing or improving a public landing page or comparing directions. Not for porting into the app.

Full guide: invoke the landing-page-designer skill.
