# landing-page-designer digest

Designs landing-page proposals as self-contained HTML grounded in product code, real captures and brand: one memorable device per page, a choreographed hero film, a verification bar.

## Always-on rules

- Draw, do not refactor. Output is proposals under `<proposals-dir>/<date>/<product>/`; do not touch shipping app code.
- Do not commit or push unless the owner says so.
- Research first: facts table (claim, value, source file) from code, not marketing. Verify counts and names in code.
- Flag inconsistencies in NOTES.md; never fix silently. Label sample data on the page.
- Bar: a stranger gets what, who and why in five seconds; one product-only device; concrete claims; real pixels over illustration; state the trade-off.
- Keep each product's own mark, accent and tokens in both themes. Fonts: only the product's own, as woff2.
- Pick a personality before layout. Avoid the default skeleton (eyebrow, h1, lede, two buttons, trust list, glow).
- Hero film: 4-8 s, plays once, settles on a static final state that is plain HTML. Visible Pause/Replay. Plot only real behaviour.
- Motion: content visible by default. Opacity only in one-shot reveals. Scroll-linked effects animate transform, clip-path or stroke only.
- Motion lib: CSS/WAAPI default; optionally one inlined vanilla lib (`motion` `animate`/`scroll`/`inView`, GSAP, anime.js) counted in 200 KB, no CDN (`motion/react` is for React ports only).
- Captures: from the running product only, cropped with intent, both themes, separate phone crops. Crop out stale branding.
- Work in rounds: 3 small directions per product, owner feedback, one recommendation with its reason.
- Hero: the final state is in the HTML. Motion enhances it; never type the h1 or fill the hero late (that is the LCP element).
- Budgets on the built page: LCP at most 1.5 s, CLS at most 0.1, and a section nav reachable under 900 px.
- Share tags complete (og:image, og:title, twitter:card) and every link checked, not just rendered.
- One hue per product; claims bound to code; number sections only when they are a real sequence.

## Hard constraints

- Forbidden: stock photography, purple gradients, bento grids of grey cards with an icon each, "Trusted by 10,000 teams", invented testimonials, fake metrics.
- Each page: self-contained HTML, inline CSS and SVG, no CDN, under 200 KB excluding captures (one optional inlined/bundled motion library counts toward the 200 KB).
- Light and dark via `data-theme` with a toggle. One h1, skip link, focus-visible, 44 px targets.
- Before showing: project-local axe x8 over local HTTP (`wcag2a/2aa/21a/21aa/22a/22aa` + best-practice; 390x844, 1440x800, light/dark, motion/reduced, scrolled) 0 violations; parser check; smoke test; inspect screenshots.
- State what is not covered: screen readers, Safari/Firefox, real devices, user testing.

Invoke when: proposing or improving a public landing page or comparing directions. Not for porting into the app.

Full guide: invoke the landing-page-designer skill.
