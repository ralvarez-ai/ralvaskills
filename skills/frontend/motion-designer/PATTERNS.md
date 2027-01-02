# Motion Designer - Patterns

Detailed implementation patterns for SVG, scroll-driven CSS, React SSR motion, View Transitions, Canvas 2D lifecycles, native disclosures and instrument polish. Part of [SKILL.md](SKILL.md); copyable CSS/TS skeletons live in [RECIPES.md](RECIPES.md).

## 1. SVG and scroll-driven motion

- **Normalize and guard SVG stroke draws.** Set `pathLength="1"` on `<path>` with a buffered dash/offset (such as `1.05`, or `102` with `pathLength="100"`) so float rounding never leaves a stray dot, and hide `round`/`square` caps while collapsed. Gate the hidden start state behind a JS-ready class plus `@media (prefers-reduced-motion: no-preference)` so vectors stay visible if JS fails or reduced motion is active.
- **Anchor SVG transforms.** Always set `transform-box: fill-box; transform-origin: center;` before scaling or rotating an inner SVG node, otherwise it pivots around the `<svg>` origin.
- **Progressive scroll-driven CSS.** Wrap `animation-timeline: view()` or `scroll()` inside `@supports (animation-timeline: view())` and `@media (prefers-reduced-motion: no-preference)` so browsers without support show the settled end state cleanly. Animate `transform`, `clip-path`, or `stroke` only (never `from { opacity: 0 }` on text, which fails contrast mid-scroll). Declare `animation-timeline` and `animation-range` **after** the `animation` shorthand (putting `animation` later resets `animation-timeline` to `auto` so it plays on load). Choose an `animation-range` that completes within reachable max scroll (for example `entry 0% entry 100%`), because a range such as `cover 28%` with `both` stalls bottom-of-page elements before settling on short viewports.
- **Scroll-step cross-coupling (editorial to stage).** Trigger live stage updates (highlighting diagram nodes, pulsing signal paths, switching telemetry views) from scrolling narrative bands via `IntersectionObserver` (`rootMargin`) instead of wheel listeners or scroll-jacking.
- **Never scroll-jack.** Do not hijack wheel velocity or lock page scrolling to drive timelines.

## 2. Bundle-safe React motion and SSR

- **Final state first:** markup carries the settled state; motion enhances it. Gate every hide or animate rule behind a motion class or a `motionAllowed()` check.
- **Lazy features and SSR safety:** wrap React apps in `<MotionConfig reducedMotion="user">` and `<LazyMotion features={loadFeatures} strict>` where `loadFeatures` dynamically imports `domMax` outside the entry chunk. Never pass `initial={{ opacity: 0 }}` on SSR-rendered `m.*` elements; keep the final state in HTML and gate dynamic motion behind a client-only `mounted && motionAllowed()` check.
- **Reduced motion and cleanup:** honor `prefers-reduced-motion` with `MotionConfig reducedMotion="user"` or `useReducedMotion()`, `gsap.matchMedia()`, or an equivalent gate. Tree-shake named imports, dispose on unmount (`useGSAP()`, effect cleanup), and measure added gzip bytes against the page budget.

## 3. Scoped and MPA View Transitions

- **Isolate local updates from root wipes:** when a page uses both a root circular theme wipe (`::view-transition-new(root)`) and local list/filter reflows, tag local updates with `html[data-vt="local"] { view-transition-name: none; }` so local transitions never hijack the root snapshot.
- **Native MPA transitions:** for static multi-page sites, prefer native cross-document View Transitions (`@view-transition { navigation: auto; }`) with `view-transition-name` continuity on shared titles and chips while shell chrome stays anchored.
- **Reduced-motion gate:** suppress `::view-transition-*` under `prefers-reduced-motion: reduce` (or skip `document.startViewTransition()` in JS); see [SKILL.md §6](SKILL.md#6-accessibility-and-video-frame-0-gates).

## 4. Interactive Canvas 2D scene lifecycle

- Cap `devicePixelRatio` at `2`.
- Pause the `requestAnimationFrame` loop when offscreen (`IntersectionObserver`) or hidden (`visibilitychange`).
- Clamp per-frame `dt` (e.g. `<= 0.05 s`) so tab resume never explodes velocities.
- Render a single settled frame under `prefers-reduced-motion: reduce`.
- Expose a deterministic `?freeze=<t>` render hook for visual regression.
- Provide a visible Pause/Replay control whenever motion lasts longer than 5 s (WCAG 2.2.2).

## 5. Native accordions and SVG pulse paths

- Pair `<details>::details-content` with `interpolate-size: allow-keywords` and `transition-behavior: allow-discrete` for zero-JS height animations (disabled on `prefers-reduced-motion: reduce`); fall back to `grid-template-rows: 0fr` to `1fr` on small regions where broader support is needed.
- For cross-panel connectors, measure endpoints via `ResizeObserver` on a pixel-matched `viewBox`, skip curves when stacked on narrow viewports, and gate `<animateMotion>` pulse circles on reduced motion and `forced-colors`.

## 6. Instrument polish (fine pointer only)

- **Specular border sheen:** machined 1px border highlight via a `::before` pseudo-element using `mask-composite: exclude` (zero text blur), running on fine pointers only and hidden under `prefers-reduced-motion: reduce` and `forced-colors: active`.
- **Restrained 3D tilt and magnetic CTAs:** keep tilt `<= 2.5deg` and magnetic CTA wrappers `<= 4px` spring pull without altering child button CSS transitions.
- **Vertical-drum odometers:** mechanical integer counters render plain exact integers during SSR and reduced motion.
