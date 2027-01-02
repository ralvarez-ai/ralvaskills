# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

One motion library per project or surface, never two for the same job. Browser-native CSS transitions, `@starting-style`, scroll-driven CSS, View Transitions API and WAAPI come first.

| Dependency | Version | License | Excels at | Use for |
| --- | --- | --- | --- | --- |
| `motion` (`motion/react`) | 15.0 | MIT | React 19 declarative `motion`/`m` components, `AnimatePresence` exits, `layout`/`layoutId` shared elements, gestures/drag, springs, `useScroll`/`useTransform`, `MotionConfig reducedMotion="user"`; also vanilla `animate()` and Vue | Default for React sites and apps: item/list transitions, dialogs/sheets with enter/exit, shared-element moves, drag and layout changes |
| `gsap` (+ `@gsap/react`) | 3.15 (v4 beta) | GreenSock standard no-charge license (free for commercial use, not OSI) | Imperative timeline sequencing, `ScrollTrigger`, `SplitText`, `Flip`, `MorphSVG`, `MotionPath`; framework-agnostic; `useGSAP()` for React cleanup | Bespoke landing-page hero films, scroll-driven stories and SVG morphing where the timeline is the point; not ordinary app UI states |
| `animejs` | 5.1 | MIT | Lightweight vanilla engine: CSS/SVG/HTML/Canvas/WebGL/WebGPU, timelines, stagger, SVG drawing, visual editor; no React layer | Vanilla, SVG and creative demos or self-contained HTML when you can track the major |

## Notes

- **`motion` (`framer-motion` successor):** load via `<LazyMotion features={loadFeatures} strict>` with async `domMax` import outside the entry chunk; never pass `initial={{ opacity: 0 }}` on SSR-rendered `m.*` elements. See [PATTERNS.md §2](PATTERNS.md#2-bundle-safe-react-motion-and-ssr).
- **`gsap`:** v3 (`3.15`) is the stable production line; v4 is in beta. Dispose timelines with `useGSAP()` or effect cleanup and gate animations with `gsap.matchMedia()`.
- **`animejs`:** v5 shipped as a breaking major from v4; wait for v5 to settle before adopting it in long-lived production code.
- **No CDN in self-contained HTML proposals:** bundle at most one library and count its gzipped bytes against the proposal budget.

_Last reviewed: 2026-12-20_
_Skill version at last review: 1.4.0_
