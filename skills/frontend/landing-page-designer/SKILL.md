---
name: landing-page-designer
version: 1.6.0
description: Design and ship product and multi-project/portfolio landing pages grounded in code, real captures and brand - proposal rounds in self-contained HTML and production builds with interactive proof devices, tech-to-work provenance matrices, hero films, command-center catalogues, zero-runtime static budgets, and an accessibility verification bar (axe x8/x12, parser check, smoke test). Use when asked to draw, propose, build or improve a public/landing page, compare directions, or "make it more attractive / more dynamic". Upstream concept work is website-concept-designer; app screens are ui-ux-architect.
---

# Landing page designer (proposal rounds)

The method for proposing landing pages in rounds, what each decision rests on, and the checks a page must pass before anyone sees it. Upstream of this skill: [website-concept-designer](../website-concept-designer/SKILL.md) (what the site is). Downstream: [ui-ux-architect](../ui-ux-architect/SKILL.md) (porting into the app).

## 0. The job, and what it is not

- **Proposal rounds vs shipped sites:** In proposal rounds, output self-contained vanilla HTML under `<proposals-dir>/<date>/<product>/` (200 KB budget, no CDN) and do not touch shipping app code. When explicitly building or upgrading a shipped landing page (React/Astro/Vite), consume shared design tokens, derive counts/versions/paths at build time via a generator script, prerender final-state HTML, pin any inline boot script with a CSP SHA-256 hash in headers, and lazy-load any motion library outside the entry chunk. Zero-framework static landings (Astro or vanilla HTML + Canvas 2D + CSS/WAAPI) can deliver rich interactivity within a tight JS budget (`<= 30 KB` gzipped on interactive hero routes, `<= 5 KB` on static routes) with full JS-off HTML parity.
- A page is **finished** only when it passes the verification bar (section 8) and its claims are traced (section 2).
- Work in **rounds**. Each round produces new directions, keeps the old ones as an idea library, and ends with a recommendation and the reason it beats the others.

## 1. The bar (what "impressive" means)

Judge every screenshot against this list.

1. **Five seconds.** A stranger can say what the product does, who it is for, and why it differs, from the first viewport alone.
2. **One device.** The page is remembered for one specific, product-only thing, not a colour. Good devices are literal: the cursor in the logo used as a real cursor; a real number that moves; an agent-to-server exchange shown as the two calls it really is; a push arriving on a phone at the moment the copy says.
3. **Concrete, not abstract.** Every claim points at something in the product or its code.
4. **Real pixels beat illustration.** A cropped screenshot of the running product beats any drawing of it.
5. **Say the trade-off.** Copy states what it does, who it is for, and the one thing it accepts in exchange (self-hosted: your updates and backups; one shared service: one more dependency; delivery only: policy stays in the app).
6. **Forbidden:** stock photography, purple gradients, bento grids of grey cards with an icon each, "Trusted by 10,000 teams", invented testimonials, fake metrics.

## 2. Research first: facts with sources

Before drawing, build a **facts table** per product: claim, value, source file. Read the code, not the marketing.

- **Where to look:** `README.md`, `AGENTS.md`/`CLAUDE.md`, design docs and ADRs, `CHANGELOG.md`, validators and error codes, tool/endpoint registrations, wire/proto mappings, worker/retry constants, the brand mark component, the theme tokens file, the existing landing view.
- **Facts worth finding:** exact tool names and how many are destructive; error codes and messages; constants (retry attempts, backoff base and cap, poll interval, trust limits); request fields (count them in the wire mapping, not the doc); routes; real quick-start commands.
- **Verify counts and names in code.** Docs drift: a documented "six fields" can be eight in code; a README can point at a directory that no longer exists; a hero example can use a unit the server rejects.
- **Flag, never fix silently.** Inconsistencies (stale branding in captures, captures that disagree, doc vs code) go in `NOTES.md` and, if relevant, on the page.
- **Label illustrative data on the page** (sample entries, ids, times, notification text). The reader must tell real from sample without the notes.

## 3. Brand and family

- **Each product keeps its own mark and accent.** Copy the real mark path from its component and the real tokens (backgrounds, text, muted, accent, accent-text, semantic colours) from the tokens file, both themes.
- **Fonts: only the product's own**, copied as woff2 into `fonts/`. Inspect them before choosing a type voice:
  ```bash
  python -c "from fontTools.ttLib import TTFont; t=TTFont('inter-latin.woff2'); print([(a.axisTag,a.minValue,a.maxValue) for a in t['fvar'].axes])"
  ```
  A variable font declared over its full weight range can give hairline numerals for one product and kinetic heavy weight for another, with no new fonts.
- **An org brand kit is family, not template.** Use it for small shared details (a kicker mark, a footer credit in `currentColor`), never as the product's identity.
- **Family layer:** one shared file with spacing, type and motion tokens, header, buttons, kicker, section rail, film control, copy button, footer and the motion kit. Products override colour, type voice and composition. Several pages should read as siblings with distinct personalities.

## 4. Art direction per product

Decide a **personality** before layout; let it drive type, grid, colour weight and pace. Examples that worked:

| Personality | Type voice | Composition and pace |
|---|---|---|
| Calm, editorial (finance) | One huge hero figure in a light weight with tabular numerals; mono for ledger lines | Generous whitespace, asymmetric grid, a night band, one full-bleed real capture |
| Loud, kinetic (fitness) | Black weight, tight negative tracking, oversized numerals | Full-bleed accent band with a ticker, hard rules, loud and quiet sections alternating |
| Technical, exact (identity) | Mono callouts, big mono numerals | Hairline grid ground, numbered figures with captions, annotated diagrams |
| Terse, rhythmic (notifications) | Giant mono status words | A time ruler as recurring motif, negative space, a pinned section |

- **Avoid the default skeleton** (eyebrow, h1, lede, two buttons, trust list, glow) unless you change it with intent. A round where every product shares one skeleton has failed.
- **Pace a long page** like a film: a quiet section, a loud one, one full-bleed moment, a dark band, a change of background. Uniform spacing reads as stitched.
- **Design 390 px on purpose:** own crops of captures for phones, diagrams that reflow (stack, side bus) instead of shrinking, film content above the fold.
- **Contact sheet check:** render all products' first viewports side by side (both themes, 1440 and 390). Look for sameness and family breaks.

## 5. The hero film

One choreographed sequence per product that tells the product in 4 to 8 seconds and **settles on a static final state**.

- **The final state is the plain HTML.** JS off and reduced motion show it at once; the film only animates towards it (a `reset()` for the start state, steps `[ms, fn(instant)]`, `end()` cleanup).
- **Protect the LCP element.** Never hide or character-type the `h1` or hero LCP element in `reset()` or the film timeline; it must paint at `opacity: 1` immediately (animate secondary layers or compositor-only transforms instead).
- **Plays once on view**, never loops; pauses when the tab is hidden; has a visible **Pause/Replay** control (WCAG 2.2.2). Typing inside a film (secondary copy only, never the LCP `h1`) is driven by the film timeline so Pause freezes it too.
- **Tell the truth in sequence.** Use real behaviour as the plot: request → rejected with the real error → resend → saved; three copies → one; queued → poll → sent. Do not fake a highlight the data does not support.
- **Shared-element moves** (a total flying into the hero figure, tables flying into one database) make one scene instead of a list of reveals.
- Accessible text: the visible typed layer is `aria-hidden`; the full sentence is in an `.sr` span once.

- **Six proof archetypes worth building on shipped landing pages** (adapt to the product's domain, never clone layouts blindly):
  1. *Living grid hero + scenario playground:* subtle orthogonal SVG blueprint traces (`pathLength="1"` in JSX, kept clear of fixed side rails, paused/hidden on reduced motion), a single-line desktop headline with an inline CTA/metrics strip so every step starts above the `1440x800` fold, a multi-scenario switcher propagating live into downstream manifest/code panels, and a single-line protocol/wire ticker.
  2. *1-to-N fan-out visualizer:* an interactive schematic fanning cubic Bezier paths from one source of truth through hubs into clickable target/client nodes, paired with an `aria-live` spec ledger showing exact config paths, commands, and permission tiers.
  3. *Measured cross-panel Bezier wires:* a `ResizeObserver`-backed SVG overlay connecting active table/list rows across split desktop gutters to matching code/JSON blocks (with optional `<animateMotion>` pulses; automatically hidden when stacked on mobile or under reduced motion/forced-colors).
  4. *Instrument finish + magnetic controls:* cursor-tracking 1px specular border highlights (`mask-composite: exclude`, fine pointer only, zero text blur), restrained 3D tilt (`<= 2.5deg`), subtle magnetic CTA wrappers (`<= 4px` pull that leave child button transitions intact), and mechanical vertical-drum odometers for live integer counts (plain exact text on SSR and reduced motion).
  5. *Command-center catalogue:* instant search with `/` keyboard shortcut and `Escape` clear, derived placeholder count, empty-state recovery, hover peer proximity highlighting (never dimming readable text with `opacity < 1`), an SVG area+bar sparkline with HTML-positioned crosshair/circular beacon paired with an accessible `<input type="range">` scrubber, and an `Escape`-closable detail inspector with a copyable command.
  6. *Interactive capability matrix and coupled stage (multi-project and portfolio landings):* replace static badge walls and grey icon bento grids with a grouped domain-and-technology matrix where hovering or clicking a skill cross-highlights the real shipped projects, apps, or sites that use it (decoupled `hovered ?? selected` state; accent border/badge highlights, never `opacity < 1` text dimming), paired with category filter pills using scoped local View Transitions (`html[data-vt="local"]`) and interactive section controls that dispatch live pulse/trace events into embedded canvases or diagrams.

## 6. Motion rules

- **Gate:** content visible by default; a head script adds `html.anim` only when `prefers-reduced-motion` allows; every hide or animate rule sits under `.anim`.
- **Opacity only in one-shot reveals** (IntersectionObserver, ends at 1). Scroll-linked effects (`animation-timeline: view()/scroll()`, sticky scrubbing) animate **transform, clip-path or stroke only**: a half-transparent text state fails contrast in axe.
- Allowed: CSS scroll-driven animations with static fallback, View Transitions for the theme switch (circular wipe from the toggle), CSS `linear()` springs, variable-weight animation, count-ups that write the final text when motion is off.
- **Motion library:** dependency-free CSS/WAAPI is the default. When one device genuinely needs a timeline, shared-element or scroll orchestration, allow **one** bundled library per page and count its bytes in the proposal budget (or lazy-load it outside the entry chunk on a React/Vite shipped site). For zero-build vanilla HTML proposals, use vanilla `motion` (`animate`/`scroll`/`inView`), GSAP (`ScrollTrigger`, `SplitText`, `Flip`, SVG morphing), or anime.js (lightweight vanilla/SVG/Canvas timelines); reserve `motion/react` (`MotionConfig reducedMotion="user"` + `LazyMotion` with async `domMax`) for React builds with a bundler (see [ui-ux-architect/MOTION.md](../ui-ux-architect/MOTION.md#9-motion-libraries)). No CDN; the page and its final state still work if the library fails to load, and the gate, opacity and transform rules above still apply.
- **Tactile craft and interactive canvases:** pair `:active` button press detents (`scale(0.97)`) and `IntersectionObserver` scroll-step stage coupling (zero scroll-jacking) with [motion-designer](../motion-designer/SKILL.md) Canvas 2D lifecycle discipline (DPR <= 2, offscreen/hidden auto-pause, clamped `dt`, `?freeze=<t>` test seam, and Pause/Replay for motion > 5 s).
- Auto-moving content (tickers, auto-play) needs a pause control and pauses on hover/focus.
- Measure layout shift; reserve space for counters and typed text.

## 7. Captures

- **From the running product only**, never a mockup of it. Seed demo data deterministically so numbers agree across captures (or say on the page that they do not).
- Crop **with intent** (one panel per point), both themes, 2x, plus separate phone crops.
- **Crop out stale branding** and flag it. Say in captions when the UI language differs from the page's.
- Implement as a light/dark `<img>` pair with `height:auto`, a meaningful `alt`, and markers positioned in the capture's coordinate space (measure it; markers drift).
- If the build is blocked (private packages, missing token), say so, label drawn data as illustrative, and list the exact unblock.

## 8. Hard requirements and verification bar

- Every page (proposal or shipped build):
  - Proposal HTML stays self-contained with inline CSS/SVG, **no CDN**, only the product's fonts, under **200 KB** excluding captures. Shipped builds prerender final-state HTML, pin inline boot scripts by CSP SHA-256 hash in `_headers`, emit zero bundler chunk-size warnings, and pass CSS naming lint (see `repo-tooling-architect`).
- Light and dark via `data-theme` with a toggle (stored preference, system default).
- Landmarks, one `h1`, heading order without gaps, skip link, focus-visible, 44 px targets, forced-colors fallback.

Checks (all must pass before showing anyone):
1. **Project-local verification script (e.g. `verify.js`, not bundled in this skill):** serve the proposal over a local HTTP server (not `file://`, which blocks cross-origin stylesheet reads) and run `axe-core` (current 4.14.x+ via Playwright or `@axe-core/playwright`) with tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22a`, `wcag22aa`, `best-practice` (`wcag21a` covers `label-content-name-mismatch`, WCAG 2.5.3) at **390x844 and 1440x800 × light/dark × motion/reduced = 8 runs, zero violations**. Scroll the full page first in both motion and reduced-motion runs so reveals fire and `loading="lazy"` images load. Also: no horizontal scroll; images blocked still readable; JS off still readable.
2. **HTML parser check** for swallowed text: a raw `<token>` or `<no-reply@…>` in text becomes a tag and axe will not tell you. Escape as `&lt;`.
3. **Smoke test** per page: click every control at 1440 and 390, fail on `pageerror`, run axe again in interactive end states (dialogs open, after apply).
4. **Screenshots:** settled film and reduced motion, both themes, both widths. Look at them and iterate at least twice as a harsh art director.
5. **Say what is not covered:** screen reader, Safari/Firefox, real devices, user testing of the five-second claim.
6. **Ship bar:** the hero's final state, the LCP/CLS budgets, the mobile nav, share tags and link check, code-bound claims, one hue per product and numbering only real sequences are in [REFERENCE.md](REFERENCE.md#ship-bar-skillmd-section-8).

## 9. Traps (each cost time once)

The 12 traps (specificity, hidden-element measuring, opacity contrast, list roles, overflow, class collisions, `cqw`, `aria-label`, f-strings, lazy images, stale assembly) are in [REFERENCE.md](REFERENCE.md#traps-skillmd-section-9-each-cost-time-once).

## 10. Process

1. **Read** the brief/handoff, the product code and docs; build the facts table and flags (section 2).
2. **Inventory brand:** mark path, tokens, fonts (axes), existing captures and their problems.
3. **Round of directions:** 3 small, different directions per product, each built around one device. Keep them as the idea library.
4. **Owner feedback** → combine the best ideas into a long page (section rail, FAQ, real quick start with copy button, a weighted "what you accept" block).
5. **Raise the ceiling:** a shared family layer first, then one art-directed page per product with a hero film. Independent products can be built in parallel (one agent per product, family layer read-only, suggestions reported back and applied once, then all pages rebuilt and re-verified).
6. **Review together:** contact sheets, consistency fixes in the family layer, full re-verification.
7. **Deliver:** per product a `NOTES.md` (concept, real vs sample, flags, verification table); a `HANDOFF.md` for the next session (goal, decisions, flags, weaknesses, next ideas); viewing-only standalone previews with fonts and captures inlined; a short summary with one recommendation per product and why it wins.

## 11. Files and tools

The suggested proposals file tree and project-local tool conventions are in [REFERENCE.md](REFERENCE.md#files-and-tools-skillmd-section-11). No `_tools/` scripts ship in this skill; if reusing scripts from an earlier proposal session, replace any hard-coded `sys.path`/output paths and point them at current `axe-core` (4.14.x+) in the project's `node_modules`, serving pages over local HTTP (not `file://`).

## 12. Checklist before you show a page

- [ ] First viewport passes the five-second test; the one device is visible there.
- [ ] Every number and name traced to a file; sample data labelled on the page; flags in `NOTES.md`.
- [ ] Trade-off stated plainly and given visual weight.
- [ ] Hero film settles; final state is the default HTML; Pause/Replay works; reduced motion and JS off read fine.
- [ ] Scroll-linked effects use transform/clip/stroke only; reveals are one-shot.
- [ ] 390 px designed (own crops, reflowed diagrams), not just stacked.
- [ ] Project-local axe verifier ALL CLEAN (8 runs over local HTTP), parser check clean, smoke test clean, under 200 KB.
- [ ] Looked at the screenshots, both themes, both widths, and changed something because of what you saw.

## 13. Performance gates and shared verification (December 2026)

- **No idle `requestAnimationFrame` loops**: pause or cancel rAF when the canvas/SVG is offscreen, hidden, or settled. Measure idle frames in the performance panel.
- **No synchronous layout reads in `pointermove`**: cache `getBoundingClientRect()` and sizes; read once on resize/intersection.
- **No CSS `filter: blur()` on animated canvas/SVG layers**; it forces expensive repaints each frame.
- **Static fallback for 3D scenes**: when `prefers-reduced-motion` matches or WebGL is unavailable, render a composed static frame, not an empty box, and release GPU resources on unmount.
- **Use the shared `verify-site` script** (harvested from `ralvarez.dev`) across every landing site: axe at mobile/tablet/desktop/wide viewports, JS-off check, font-weight coverage (a 700 face prevents faux-bold), `scroll-margin-top >= sticky header`, gzip size budget, metadata/canonical/OG checks.
- **Make the verification reproducible** in `package.json` and CI rather than a one-off manual check.
