# motion-designer (digest)

Cross-surface motion systems: one tool per surface, semantic tokens, GPU-only performance, SVG/scroll choreography, CSS sandboxes and reduced-motion gates.

## Always-on rules
- Scope motion tooling by surface and record it in an ADR: zero animation libs in static renderers; CSS/WAAPI first for UI (`motion/react` only when needed); at most one JS engine (`anime.js` or `GSAP`) for brand sites; Remotion + `ffmpeg` for reels; Manim offline inside Remotion for explainers.
- Use named duration (`instant`/`fast`/`base`/`slow`) and easing (`enter`/`exit`/`move`/`snap`) tokens; exits faster than entrances; UI travel 4-16 px, scale from 0.95, total stagger under 400 ms.
- Animate compositor-only properties (`transform`, `opacity`, `clip-path`, SVG `stroke-dash*`). Never animate layout geometry or write `transition: all`.
- On SVGs, use `pathLength="1"` for stroke draws and `transform-box: fill-box; transform-origin: center;` before scaling or rotating inner nodes.
- Prototype motion presets in a zero-dependency CSS sandbox (presets, replay, reduced-motion toggle, token readout) before installing a JS library.
- Honor `prefers-reduced-motion: reduce` and mirror it via attribute specificity (no `!important`); keep autoplay > 5 s pausable (WCAG 2.2.2) and under 3 flashes/s.
- Keep video/reel frame 0 at `opacity: 1` for thumbnail covers and ship burned-in captions or a `.vtt` track.

## Hard constraints
- Never mix two JS animation libraries on the same surface or leak motion packages into static still renderers.
- Never scroll-jack, hide final state behind unfinished JS animations, or block input during transitions.

Invoke the full skill when: choosing a motion stack, designing motion tokens or sandboxes, choreographing web/SVG animation or reviewing motion accessibility.

Full guide: invoke the motion-designer skill.
