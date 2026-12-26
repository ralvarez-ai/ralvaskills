---
title: Review the site for adopting a motion library (Motion, GSAP or anime.js)
priority: p3
section: landing
topics:
    - landing
    - motion
---
Current site: React 19 + Vite, with a hero film, count-ups and scroll reveals; apply the motion-library guidance once the frontend skills carry it. Review whether the site should adopt a JavaScript motion library on any page, and which one. Candidates:
- Motion (https://github.com/motiondivision/motion): MIT, React-first (`motion/react`), layout/shared-element transitions, gestures, scroll hooks and reduced-motion handling. The default pick for the React sites.
- GSAP (https://github.com/greensock/GSAP): free for commercial use under GreenSock's standard no-charge license (not OSI); timelines, ScrollTrigger, SplitText, Flip and MorphSVG. Selective use for a timeline-heavy landing-film or scroll story.
- anime.js (https://github.com/juliangarnier/anime): MIT; v5 shipped in December 2026 with breaking changes from v4 and no React layer.

The site already carries motion built with CSS, WAAPI and `@ralvarez-ts/ui-landing`. Review where a library would earn its bundle and cleanup cost (hero or landing film, scroll storytelling, shared-element or list transitions) rather than replacing working CSS/WAAPI for its own sake.

Keep the constraints the site already gates: final state in HTML, reduced motion and JavaScript off read correctly, no scroll-jacking, axe/contrast clean, LCP/CLS and gzip budgets, one motion system per project, and lazy-load the library outside the entry chunk if adopted.

Done when the review records a decision with evidence: which page or device (if any), which library (or stay CSS-first), and the measured cost. No code change until that decision.

## Decision and completion (2026-12-26)

Adopted **Motion (`motion/react` `15.0.3`, MIT)** paired with native modern CSS (Scroll-Driven Animations `scroll()`/`view()`, scoped View Transitions, `@property` pointer spotlights, and `::details-content` + `interpolate-size`), preferred over GSAP (non-OSI license) and anime.js (no React layer and breaking v5).

- **Upgraded surfaces:** Header/Rail shared-element pills and continuous scroll spine; Hero protocol stage with interactive `Deny`/`Allow` gate, SVG signal beams with traveling orbs, pointer spotlight, parallax grid, and step scrubber; Manifest SVG causal conduit, step scrubber, diff sweep, and pin pulse; Files phase filter and `CLAUDE.md` trace; Catalogue release sparkline, spring counter, `layoutId` pills, scoped View Transition `--include personal` reflow, and Skill Spec Inspector; Tools safety-tier filter and magnetic row rail; Signals one-shot radar scan and JSON line trace; ThisRepo ink atmosphere and bidirectional `rsk.mod` ↔ `rsk.lock` linking; Trade-off opposing scroll settle; CopyBlock SVG checkmark draw and sweep; FAQ intrinsic accordion; Wordmark row cascade.
- **Measured bundle cost:** `motionFeatures` (`domMax`) lazy-loaded outside the entry chunk (`111.68 kB` / `38.72 kB` gz); entry chunk `411.35 kB` / `123.81 kB` gz; CSS `80.58 kB` / `14.54 kB` gz; prerendered `79.4 KB` HTML.
- **Verification:** `pnpm lint`, `pnpm typecheck`, `pnpm build`, and `node scripts/verify.mjs` (`ALL CLEAN`: CSP inline-script hash, 12 axe/overflow/reveal/count/wired runs, 4 film runs, 2 active-section runs, 3 JS-off runs); interactive Playwright + axe smoke suite clean in light and dark; visual inspection of screenshots at 1440/390 in light and dark themes.
- **Follow-up:** Cross-browser/screen-reader/touch-device checks for the new Motion and CSS platform features are noted in `ralvaskills#h0ndea`.
