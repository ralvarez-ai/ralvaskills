# motion-designer (digest)

Cross-surface motion systems: one tool per surface, semantic tokens, compositor-first performance, SVG/scroll choreography, CSS sandboxes and reduced-motion gates.

## Always-on rules
- Scope motion tooling by surface and record it in an ADR: zero animation libs in static renderers; CSS/WAAPI first for UI (`motion/react` only when needed); at most one JS engine (`anime.js` - wait for v5 stability after Dec 2026 breaking changes - or `GSAP`) for brand sites; Remotion + `ffmpeg` for reels; Manim offline inside Remotion for explainers.
- Use named duration (`instant`/`fast`/`base`/`slow`) and easing (`enter`/`exit`/`move`/`snap`) tokens; exits faster than entrances; UI travel 4-16 px, scale from 0.95, total stagger under 400 ms.
- Default to compositor-only properties (`transform`, `opacity`). `clip-path` and SVG `stroke-dash*` are paint-only (no layout, main-thread repaint); keep them small and profiled. Never animate layout geometry or write `transition: all`.
- On SVGs, keep final stroke visible by default; gate hidden stroke-draw behind JS-ready + `no-preference` with `pathLength="1"` and buffered dash (`1.05`), hide caps when collapsed, and set `transform-box: fill-box; transform-origin: center;`.
- For `animation-timeline: view()`, put `animation-timeline`/`animation-range` after the `animation` shorthand and pick a range that finishes within reachable bottom-of-page scroll (e.g. `entry 0% entry 100%`).
- Prototype motion presets in a zero-dependency CSS sandbox (presets, replay, reduced-motion toggle, token readout) before installing a JS library.
- Honor `prefers-reduced-motion: reduce`: opt presets in with `no-preference` + `:not([data-motion-reduced='true'])` (no `!important`), pair `0.01ms` with `animation-iteration-count: 1` and `scroll-behavior: auto`, and gate `::view-transition-*` / `startViewTransition`. Keep autoplay > 5 s pausable (WCAG 2.2.2) and under 3 flashes/s.
- React builds: `MotionConfig reducedMotion="user"` + `LazyMotion` async `domMax` outside the entry chunk; never `initial={{ opacity: 0 }}` on SSR elements. Scope local View Transitions (`html[data-vt="local"]`) away from root wipes.
- Instrument craft: `mask-composite: exclude` 1px specular rim (`<= 2.5deg` fine-pointer tilt), `<= 4px` magnetic CTA wrappers, plain-text-fallback drum odometers, `::details-content` accordions, and reduced-motion/forced-colors-gated `<animateMotion>` SVG pulses.
- Keep video/reel frame 0 at `opacity: 1` for thumbnail covers and ship burned-in captions or a `.vtt` track.

## Hard constraints
- Never mix two JS animation libraries on the same surface or leak motion packages into static still renderers.
- Never scroll-jack, hide final state behind unfinished JS animations, or block input during transitions.

Invoke the full skill when: choosing a motion stack, designing motion tokens or sandboxes, choreographing web/SVG animation or reviewing motion accessibility.

Full guide: invoke the motion-designer skill.
