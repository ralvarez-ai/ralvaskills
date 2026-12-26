---
name: motion-designer
version: 1.3.0
description: Cross-surface motion systems and web animation design - surface-to-tooling decision matrix (static vs CSS/WAAPI vs Canvas 2D vs motion/react, anime.js, GSAP vs Remotion/Manim), motion tokens, compositor vs paint-only property budgets, SVG and scroll-driven choreography, tactile press detents, specular/magnetic/odometer craft, scoped and MPA View Transitions, pure-CSS motion sandboxes and WCAG 2.2 reduced-motion and pause gates. Use when choosing a motion stack, designing motion tokens or sandboxes, choreographing web/SVG/Canvas animation or reviewing motion accessibility; defer UI smoothness budgets to ui-ux-architect and video rendering to remotion-architect or manim-architect.
---

# Motion designer

Chooses the smallest motion tool that fits each surface, defines reusable timing tokens, and
enforces compositor-first performance and reduced-motion accessibility before any dependency enters a
repo. Defers UI interaction budgets to [ui-ux-architect](../ui-ux-architect/MOTION.md),
frame-deterministic video rendering to [remotion-architect](../../frameworks/remotion-architect/SKILL.md),
and math/diagram clips to [manim-architect](../../frameworks/manim-architect/SKILL.md). Companion skills:
[explainer-designer](../explainer-designer/SKILL.md), [svg-designer](../svg-designer/SKILL.md),
[mockup-architect](../mockup-architect/SKILL.md) and [docs-architect](../../workflows/docs-architect/SKILL.md).
CSS and ADR skeletons live in [RECIPES.md](RECIPES.md).

## 1. Scope motion tooling by surface

Pick **one** motion tool per surface and record the boundary in an ADR (`docs-architect`) so
video libraries never leak into static renderers and heavy engines stay out of small UIs:

| Surface | Default choice | Switch criterion |
| --- | --- | --- |
| Static posts, cards, PDFs | Zero animation libraries | Never animate; render deterministic stills only |
| App UI states, dialogs, routes | CSS transitions, `@starting-style`, View Transitions API (with reduced-motion gate, see §6), WAAPI | Add `motion/react` only for coordinated exits, shared layout or drag gestures (`ui-ux-architect/MOTION.md`) |
| Brand site SVG and hero timelines | CSS first | Pick at most one JS engine: `anime.js` (lightweight vanilla/SVG; v5 shipped Dec 2026 with breaking changes from v4, wait for it to settle before betting on it) or `GSAP` (bespoke ScrollTrigger/hero timelines; v3 stable, v4 beta), never both |
| Interactive Canvas 2D hero and diagram scenes | Native Canvas 2D + `requestAnimationFrame` | Cap DPR at 2, auto-pause via `IntersectionObserver` + `visibilitychange`, clamp `dt` on resume, expose deterministic `?freeze=<t>` render seam; move to WebGL/Three.js only for real 3D shaders or meshes |
| Vertical social reels, animated stories | `remotion-architect` (React + TS) + `ffmpeg` | Use `ffmpeg` alone for simple push-ins and crossfades on stills |
| Technical/math explainers | `manim-architect` offline clips inside Remotion | Keep Manim offline; do not ship Python runtimes in web pipelines |

## 2. Motion tokens and choreography grammar

- **Semantic duration tokens.** Define named custom properties instead of scattering raw
  milliseconds: `--motion-instant` (80-100 ms), `--motion-fast` (120-160 ms),
  `--motion-base` (200-280 ms) and `--motion-slow` (360-500 ms).
- **Named easing tokens.** Pair `--ease-enter` (decelerating ease-out), `--ease-exit`
  (accelerating ease-in, shorter than entrance), `--ease-move` (ease-in-out) and `--ease-snap`
  (crisp technical curve for mechanical or industrial brands).
- **Match brand personality.** Hardware/technical products fit sharp snaps and linear wipes;
  editorial or tactile brands fit calmer ease-outs or damped springs with low overshoot.
- **Bound travel and stagger.** Keep UI movement to 4-16 px, scale from `0.95` (never `0`),
  and total first-load stagger under 400 ms so users never wait for copy to arrive.
- **Tactile press detents and CSS springs.** Pair immediate pointer press feedback
  (`:active { transform: scale(0.97); }`, gated on `no-preference`) with CSS `linear()` spring
  curves for tactile settle without JS, and keep hover and click selection decoupled
  (`active = hovered ?? selected`).

## 3. Compositor-first performance rules

- **Compositor-only (GPU-composited) properties:** `transform` and `opacity` (matches
  [ui-ux-architect/MOTION.md](../ui-ux-architect/MOTION.md)). Default here for every continuous
  or large-surface animation.
- **Paint-only (no layout, main-thread repaint) properties:** CSS `clip-path` (repaints in
  Firefox and for SVG `<clipPath>` or `path()` shapes) and SVG `stroke-dashoffset` /
  `stroke-dasharray` (repaints on the main thread every frame across browsers). Reserve them
  for small, profiled surfaces so large SVGs do not trigger mobile paint storms.
- **Ban layout-thrashing animations.** Never animate `width`, `height`, `top`, `left`,
  `margin` or `padding`, and never write `transition: all` (name exact properties).
- **Be stingy with `will-change` and filters.** Apply `will-change` only to an element with
  measured jank and clear it after settling; avoid animating large blurs or `backdrop-filter`
  surfaces on mobile GPUs.
- **Stay interruptible.** Prefer CSS transitions or WAAPI over uninterruptible keyframes for
  user-triggered states so rapid toggles reverse smoothly from the current frame.
- **Scroll-linked opacity ban.** Reserve `opacity` fade-ins for one-shot reveals
  (`IntersectionObserver`, settling at `1`). Scroll-linked CSS (`animation-timeline: view()` /
  `scroll()`) must animate `transform`, `clip-path`, or `stroke` only, because mid-scroll
  translucent text fails WCAG contrast checks in axe.

## 4. SVG and scroll-driven motion

- **Normalize and guard SVG stroke draws.** Set `pathLength="1"` on `<path>` with a buffered
  dash/offset (such as `1.05`, or `102` with `pathLength="100"`) so float rounding never leaves
  a stray dot, and hide `round`/`square` caps while collapsed. Gate the hidden start state
  behind a JS-ready class plus `@media (prefers-reduced-motion: no-preference)` so vectors stay
  visible if JS fails or reduced motion is active.
- **Anchor SVG transforms.** Always set `transform-box: fill-box; transform-origin: center;`
  before scaling or rotating an inner SVG node, otherwise it pivots around the `<svg>` origin.
- **Progressive scroll-driven CSS.** Wrap `animation-timeline: view()` or `scroll()` inside
  `@supports (animation-timeline: view())` and `@media (prefers-reduced-motion: no-preference)`
  so browsers without support show the settled end state cleanly. Animate `transform`,
  `clip-path`, or `stroke` only (never `from { opacity: 0 }` on text, which fails contrast
  mid-scroll). Declare `animation-timeline` and `animation-range` **after** the `animation`
  shorthand (putting `animation` later resets `animation-timeline` to `auto` so it plays on
  load). Choose an `animation-range` that completes within reachable max scroll (for example
  `entry 0% entry 100%`), because a range such as `cover 28%` with `both` stalls
  bottom-of-page elements before settling on short viewports.
- **Scroll-step cross-coupling (editorial to stage).** Trigger live stage updates
  (highlighting diagram nodes, pulsing signal paths, switching telemetry views) from scrolling
  narrative bands via `IntersectionObserver` (`rootMargin`) instead of wheel listeners or
  scroll-jacking.
- **Never scroll-jack.** Do not hijack wheel velocity or lock page scrolling to drive timelines.
- **Bundle-safe React motion & SSR:** wrap React apps in `<MotionConfig reducedMotion="user">` and `<LazyMotion features={loadFeatures} strict>` where `loadFeatures` dynamically imports `domMax` outside the entry chunk. Never pass `initial={{ opacity: 0 }}` on SSR-rendered `m.*` elements; keep the final state in HTML and gate dynamic motion behind a client-only `mounted && motionAllowed()` check.
- **Scoped and MPA View Transitions:** when a page uses both a root circular theme wipe (`::view-transition-new(root)`) and local list/filter reflows, tag local updates with `html[data-vt="local"] { view-transition-name: none; }` so local transitions never hijack the root snapshot. For static multi-page sites, prefer native MPA cross-document View Transitions (`@view-transition { navigation: auto; }`) with `view-transition-name` continuity on shared titles and chips while shell chrome stays anchored, gated off under `prefers-reduced-motion: reduce`.
- **Interactive Canvas 2D scene lifecycle:** cap `devicePixelRatio` at `2`, pause the `requestAnimationFrame` loop when offscreen (`IntersectionObserver`) or hidden (`visibilitychange`), clamp per-frame `dt` (e.g. `<= 0.05 s`) so tab resume never explodes velocities, render a single settled frame under reduced motion, expose a deterministic `?freeze=<t>` render hook for visual regression, and provide a visible Pause/Replay control whenever motion lasts longer than 5 s (WCAG 2.2.2).
- **Native accordions & SVG pulse paths:** pair `<details>::details-content` with `interpolate-size: allow-keywords` and `transition-behavior: allow-discrete` for zero-JS height animations (disabled on `prefers-reduced-motion: reduce`). For cross-panel connectors, measure endpoints via `ResizeObserver` on a pixel-matched `viewBox`, skip curves when stacked on narrow viewports, and gate `<animateMotion>` pulse circles on reduced motion and `forced-colors`.
- **Instrument polish (fine pointer only):** machined 1px specular border sheen via a `::before` pseudo-element using `mask-composite: exclude` (zero text blur) paired with optional restrained 3D tilt (`<= 2.5deg`), subtle magnetic CTA wrappers (`<= 4px` spring pull without altering child button CSS transitions), and mechanical vertical-drum odometers that render plain exact integers during SSR and reduced motion.

## 5. Pure-CSS motion sandboxes before dependencies

- **Prototype before installing packages.** Before pulling a JS animation library into a viewer
  or app, build a zero-dependency CSS sandbox inside `mockup-architect` or the review hub.
- **Required sandbox controls.** Include selectable preset tabs, a replay button (re-trigger
  via key/class reset), an explicit reduced-motion toggle, and live readout of the active
  duration and easing tokens.
- **Final state first.** Markup must carry the readable settled state so information never
  depends on an animation finishing.

## 6. Accessibility and video frame-0 gates

- **Honor `prefers-reduced-motion: reduce`.** Remove travel, zoom, parallax and autoplay; keep
  at most a short opacity change or instant cut. Pair `animation-duration: 0.01ms` with
  `animation-iteration-count: 1` (otherwise `infinite` loops flicker rapidly, risking WCAG
  2.3.1) and set `scroll-behavior: auto`.
- **Gate View Transitions explicitly.** `document.startViewTransition()` still animates
  `::view-transition-*` under `prefers-reduced-motion: reduce` unless suppressed via CSS
  (`::view-transition-group(*), ::view-transition-old(*), ::view-transition-new(*) { animation: none; }`)
  or a JS `matchMedia('(prefers-reduced-motion: reduce)')` check that skips `startViewTransition`.
- **Avoid `!important` in sandbox overrides.** Opt motion presets **in** via
  `@media (prefers-reduced-motion: no-preference)` plus `:not([data-motion-reduced='true'])`
  (or `@layer`) so later preset selectors never override reduced-motion rules.
- **WCAG 2.2.2 and 2.3.1.** Any autoplaying motion lasting longer than 5 s needs a pause, stop
  or hide control; nothing may flash more than three times per second.
- **Video frame-0 legibility.** On reels and video compositions, keep the opening hook and
  subject at `opacity: 1` on frame 0 so platform thumbnails and covers never render blank.
  Always pair video with burned-in captions or a `.vtt` track.

## 7. Review checklist

| Check | Pass criteria |
| --- | --- |
| Surface ADR | One motion tool assigned per surface; no library leaked into static renderers |
| Zero `transition: all` | Grep finds no `transition: all` or `transition-all` |
| Compositor-first | Continuous/large motion uses `transform` and `opacity`; `clip-path` and `stroke-dash*` are scoped to small, profiled paint-only effects; no layout properties |
| Reduced motion | Both OS emulation and sandbox toggle drop movement without `!important`; `0.01ms` pairs with `animation-iteration-count: 1` and `scroll-behavior: auto`; View Transitions gated |
| Interruptibility | Rapid hover/toggle/close reverses cleanly without snapping or blocking input |
| Frame-0 & captions | Frame-0 still shows readable hook; video ships burned-in captions or `.vtt` |
| Autoplay > 5 s | Visible pause/stop/hide control present; muted by default |
| Scroll-linked contrast | `animation-timeline: view()` / `scroll()` animates transform/clip/stroke only, never text opacity |
| Canvas 2D scenes | DPR <= 2, offscreen/hidden auto-pause, clamped `dt`, reduced-motion static frame, `?freeze` seam |

## Cross-skill ties

- [ui-ux-architect](../ui-ux-architect/MOTION.md) - INP/CLS/frame-time budgets and React
  interaction patterns (`motion/react`).
- [remotion-architect](../../frameworks/remotion-architect/SKILL.md) - frame-deterministic
  video compositions and MP4 rendering.
- [manim-architect](../../frameworks/manim-architect/SKILL.md) - offline math/diagram clips for explainers.
- [explainer-designer](../explainer-designer/SKILL.md) - teaching-video structure and cues.
- [svg-designer](../svg-designer/SKILL.md) - clean SVG geometry and `viewBox` prep before
  animating vectors.
- [mockup-architect](../mockup-architect/SKILL.md) - preview pages for motion sandboxes.
- [docs-architect](../../workflows/docs-architect/SKILL.md) - surface-scoping ADR records.

## Out of scope

- Remotion API details, Zod props, or encoding flags: use `remotion-architect`.
- Detailed INP, LCP, CLS and optimistic-UI budgets: use `ui-ux-architect/MOTION.md`.
- Manim scene scripting and narration pacing: use `manim-architect` and `narration-writer`.
