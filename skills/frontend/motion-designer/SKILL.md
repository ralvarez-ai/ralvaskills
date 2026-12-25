---
name: motion-designer
version: 1.0.1
description: Cross-surface motion systems and web animation design - surface-to-tooling decision matrix (static vs CSS/WAAPI vs motion/react, anime.js, GSAP vs Remotion/Manim), motion tokens, GPU-only property budgets, SVG and scroll-driven choreography, pure-CSS motion sandboxes and WCAG 2.2 reduced-motion and pause gates. Use when choosing a motion stack, designing motion tokens or sandboxes, choreographing web/SVG animation or reviewing motion accessibility; defer UI smoothness budgets to ui-ux-architect and video rendering to remotion-architect or manim-architect.
---

# Motion designer

Chooses the smallest motion tool that fits each surface, defines reusable timing tokens, and
enforces GPU-only performance and reduced-motion accessibility before any dependency enters a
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
| App UI states, dialogs, routes | CSS transitions, `@starting-style`, View Transitions API, WAAPI | Add `motion/react` only for coordinated exits, shared layout or drag gestures (`ui-ux-architect/MOTION.md`) |
| Brand site SVG and hero timelines | CSS first | Pick at most one JS engine: `anime.js` (lightweight vanilla/SVG) or `GSAP` (bespoke ScrollTrigger/hero timelines), never both |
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

## 3. Compositor-only performance rules

- **Animate GPU-friendly properties only.** Stick to `transform`, `opacity`, `clip-path`, and
  SVG `stroke-dashoffset` / `stroke-dasharray`.
- **Ban layout-thrashing animations.** Never animate `width`, `height`, `top`, `left`,
  `margin` or `padding`, and never write `transition: all` (name exact properties).
- **Be stingy with `will-change` and filters.** Apply `will-change` only to an element with
  measured jank and clear it after settling; avoid animating large blurs or `backdrop-filter`
  surfaces on mobile GPUs.
- **Stay interruptible.** Prefer CSS transitions or WAAPI over uninterruptible keyframes for
  user-triggered states so rapid toggles reverse smoothly from the current frame.

## 4. SVG and scroll-driven motion

- **Normalize SVG stroke draws.** Set `pathLength="1"` on `<path>` so `stroke-dasharray: 1`
  and `stroke-dashoffset` animate identically regardless of path length.
- **Anchor SVG transforms.** Always set `transform-box: fill-box; transform-origin: center;`
  before scaling or rotating an inner SVG node, otherwise it pivots around the `<svg>` origin.
- **Progressive scroll-driven CSS.** Wrap `animation-timeline: view()` or `scroll()` inside
  `@supports (animation-timeline: view())` so browsers without support show the settled end
  state cleanly.
- **Never scroll-jack.** Do not hijack wheel velocity or lock page scrolling to drive timelines.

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
  at most a short opacity change or instant cut.
- **Avoid `!important` in sandbox overrides.** Mirror `@media (prefers-reduced-motion: reduce)`
  with a higher-specificity attribute selector (such as `.stage[data-motion-reduced] .card`)
  so manual preview toggles stay clean and linter-safe.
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
| Compositor-only | Animations touch only `transform`, `opacity`, `clip-path` or `stroke-dash*` |
| Reduced motion | Both OS emulation and sandbox toggle drop movement cleanly without `!important` |
| Interruptibility | Rapid hover/toggle/close reverses cleanly without snapping or blocking input |
| Frame-0 & captions | Frame-0 still shows readable hook; video ships burned-in captions or `.vtt` |
| Autoplay > 5 s | Visible pause/stop/hide control present; muted by default |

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
