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
