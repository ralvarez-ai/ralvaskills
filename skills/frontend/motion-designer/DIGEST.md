# motion-designer (digest)

Cross-surface motion systems: one tool per surface, semantic tokens, compositor-first performance, SVG/scroll choreography, CSS sandboxes and reduced-motion gates.

## Always-on rules
- Scope tooling by surface (ADR): zero libs in static renderers; CSS/WAAPI first for UI (`motion/react` only when needed); Canvas 2D + `rAF` for interactive scenes; at most one JS engine (`anime.js` or `GSAP`) for brand sites; Remotion + `ffmpeg` for reels; Manim offline inside Remotion.
- Use named duration (`instant`/`fast`/`base`/`slow`) and easing (`enter`/`exit`/`move`/`snap`) tokens; exits faster than entrances; UI travel 4-16 px, scale from 0.95, stagger < 400 ms. Pair `:active` `scale(0.97)` press detents and `linear()` springs; keep `hovered ?? selected` decoupled.
- Default to compositor-only (`transform`, `opacity`). `clip-path` and SVG `stroke-dash*` are paint-only; keep small and profiled. Never animate layout geometry or write `transition: all`.
- SVGs: keep final stroke visible; gate stroke-draw behind JS-ready + `no-preference` (`pathLength="1"`, dash `1.05`, hide collapsed caps, `transform-box: fill-box; transform-origin: center;`).
- Scroll-driven CSS (`animation-timeline: view()`): put timeline/range after `animation`, finish within reachable scroll (`entry 0% entry 100%`), animate `transform`/`clip-path`/`stroke` only (never text `opacity`). Couple narrative steps to stages via `IntersectionObserver`.
- Canvas 2D scenes: cap DPR at 2, auto-pause via `IntersectionObserver` + `visibilitychange`, clamp `dt` (`<= 0.05 s`), expose `?freeze=<t>` deterministic frame seam, show Pause/Replay when > 5 s (WCAG 2.2.2).
- Prototype in a pure-CSS sandbox (presets, replay, reduced-motion toggle, token readout) before adding a JS lib.
- Honor `prefers-reduced-motion: reduce`: opt presets in via `no-preference` + `:not([data-motion-reduced='true'])` (no `!important`), pair `0.01ms` with `animation-iteration-count: 1` and `scroll-behavior: auto`, gate `::view-transition-*` / `startViewTransition`.
- View Transitions: use native MPA `@view-transition { navigation: auto; }` on static sites; tag local updates (`html[data-vt="local"]`) away from root wipes. React: `MotionConfig reducedMotion="user"` + `LazyMotion` async `domMax`; never SSR `initial={{ opacity: 0 }}`.
- Instrument craft: `mask-composite: exclude` 1px specular rim (`<= 2.5deg` fine-pointer tilt), `<= 4px` magnetic CTAs, plain-text drum odometers, `::details-content` accordions, gated `<animateMotion>` SVG pulses.
- Video/reels: frame 0 at `opacity: 1` and ship burned-in captions or `.vtt`.

## Hard constraints
- Never mix two JS animation libraries on the same surface or leak motion packages into static still renderers.
- Never scroll-jack, hide final state behind unfinished JS animations, or block input during transitions.

Invoke the full skill when: choosing a motion stack, designing motion tokens or sandboxes, choreographing web/SVG animation or reviewing motion accessibility.

Full guide: invoke the motion-designer skill.
