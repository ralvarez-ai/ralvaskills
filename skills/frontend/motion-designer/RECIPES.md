# Motion Designer - Recipes

CSS, SVG, sandbox and ADR skeletons referenced from [SKILL.md](SKILL.md).

## 1. Motion tokens and reduced-motion override (no `!important`)

Opt preset animations **in** behind `@media (prefers-reduced-motion: no-preference)` and
`:not([data-motion-reduced='true'])` (or use `@layer`) so a later preset rule never overrides
the reduced-motion reset. Always pair `animation-duration: 0.01ms` with
`animation-iteration-count: 1` and `scroll-behavior: auto`, and suppress `::view-transition-*`:

```css
:root {
  --motion-instant: 90ms;
  --motion-fast: 140ms;
  --motion-base: 240ms;
  --motion-slow: 420ms;
  --ease-enter: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-exit: cubic-bezier(0.4, 0, 1, 1);
  --ease-move: cubic-bezier(0.4, 0, 0.2, 1);
  --ease-snap: cubic-bezier(0.2, 0.9, 0.2, 1);
}

.stage .preview-card {
  transition: transform var(--motion-base) var(--ease-enter), opacity var(--motion-fast) var(--ease-enter);
}

@media (prefers-reduced-motion: reduce) {
  :root {
    scroll-behavior: auto;
  }

  .stage .preview-card {
    animation-duration: 0.01ms;
    animation-iteration-count: 1;
    transition-duration: 0.01ms;
    transform: none;
  }

  ::view-transition-group(*),
  ::view-transition-old(*),
  ::view-transition-new(*) {
    animation: none;
  }
}

.stage[data-motion-reduced='true'] .preview-card {
  animation: none;
  transition: opacity var(--motion-instant) linear;
  transform: none;
}
```

## 2. Pure-CSS motion sandbox state pattern

Toggle presets with `data-preset` and force replay by incrementing a React `key` (or removing
and re-adding a CSS class after `void el.offsetWidth` in vanilla JS). Scope preset rules with
`no-preference` and `:not([data-motion-reduced='true'])` so they cannot override section 1.
`clip-path` is paint-only (not compositor-only in Firefox or on SVG `<clipPath>`), so reserve
it for small, profiled surfaces:

```css
@media (prefers-reduced-motion: no-preference) {
  .stage:not([data-motion-reduced='true']) .preview-card[data-preset='chamfer-wipe'] {
    animation: chamfer-wipe var(--motion-slow) var(--ease-snap) both;
  }
}

@keyframes chamfer-wipe {
  from {
    clip-path: polygon(0 0, 0 0, 0 100%, 0 100%);
    transform: translate3d(-12px, 0, 0);
  }
  to {
    clip-path: polygon(0 0, 100% 0, 100% 100%, 0 100%);
    transform: translate3d(0, 0, 0);
  }
}
```

Show the active duration, easing curve and animated properties right beside the replay button
so reviewers judge the motion contract, not just vibes.

## 3. SVG stroke-draw and centered inner transform

Keep the settled visible stroke as the default. Gate the collapsed start state behind a
JS-ready class (`.motion-ready`) and `prefers-reduced-motion: no-preference`, buffer the dash
slightly above `1` (or use `102` with `pathLength="100"`) so float rounding leaves no dot, and
hide round/square caps via `opacity: 0` while collapsed:

```css
.draw-line {
  stroke-dasharray: none;
  stroke-dashoffset: 0;
  opacity: 1;
}

@media (prefers-reduced-motion: no-preference) {
  .motion-ready .draw-line {
    stroke-dasharray: 1.05;
    stroke-dashoffset: 1.05;
    opacity: 0;
    transition: stroke-dashoffset var(--motion-slow) var(--ease-enter), opacity var(--motion-instant) linear;
  }

  .motion-ready .is-visible .draw-line {
    stroke-dashoffset: 0;
    opacity: 1;
  }
}

.logo-rotor {
  transform-box: fill-box;
  transform-origin: center;
  transition: transform var(--motion-base) var(--ease-snap);
}
```

Attach `pathLength="1"` to each `<path class="draw-line">` in the SVG markup.

## 4. Scoped View Transitions, specular rim, and native accordion

Isolate local list reflows from a root theme wipe, draw a 1px cursor-tracking specular border
without blurring inner text, and animate native `<details>` disclosures with zero JS:

```css
/* Scope local View Transitions away from root */
html[data-vt="local"] {
  view-transition-name: none;
}

/* Specular machined border (update --sx / --sy on pointer: fine only) */
.specular-panel {
  position: relative;
}
.specular-panel::before {
  content: "";
  position: absolute;
  inset: -1px;
  border-radius: inherit;
  padding: 1px;
  pointer-events: none;
  opacity: 0;
  background: radial-gradient(
    280px circle at var(--sx, 50%) var(--sy, 50%),
    color-mix(in srgb, var(--specular-color, currentColor) 75%, transparent),
    transparent 62%
  );
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor;
  mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  mask-composite: exclude;
  transition: opacity var(--motion-base) var(--ease-enter);
}
.specular-panel[data-specular="on"]::before {
  opacity: 1;
}
@media (prefers-reduced-motion: reduce), (forced-colors: active) {
  .specular-panel::before {
    display: none;
  }
}

/* Native accordion disclosure */
details::details-content {
  interpolate-size: allow-keywords;
  overflow: clip;
  contain: layout;
}
details:not([open])::details-content {
  block-size: 0;
}
@media (prefers-reduced-motion: no-preference) {
  details::details-content {
    transition: block-size var(--motion-base) var(--ease-enter), content-visibility var(--motion-base), display var(--motion-base);
    transition-behavior: allow-discrete;
  }
}
```

## 5. Progressive scroll-driven reveal

Keep the settled visible state as the default so unsupported browsers never stall off-screen.
Always place `animation-timeline` and `animation-range` **after** the `animation` shorthand
(putting `animation` later resets `animation-timeline` to `auto`). Scroll-linked timelines
must animate `transform`, `clip-path`, or `stroke` only, never `opacity` on text (mid-scroll
partial opacity fails axe contrast; reserve opacity fades for one-shot `IntersectionObserver`
reveals). Use `entry 0% entry 100%` so bottom-of-page cards finish settling at max scroll
instead of stalling mid-range (as `cover 28%` can on short viewports):

```css
@supports (animation-timeline: view()) {
  @media (prefers-reduced-motion: no-preference) {
    .reveal-card {
      animation: card-rise linear both;
      /* Must stay after the animation shorthand above. */
      animation-timeline: view();
      animation-range: entry 0% entry 100%;
    }
  }
}

@keyframes card-rise {
  from {
    transform: translate3d(0, 16px, 0);
  }
  to {
    transform: translate3d(0, 0, 0);
  }
}
```

## 6. MPA View Transitions, tactile press detent, and Canvas 2D lifecycle

Opt static multi-page navigations into native cross-document View Transitions, give controls
same-frame tactile press feedback (gated on `no-preference`), and mount Canvas 2D scenes with
bounded DPR, offscreen/hidden auto-pause, clamped `dt`, and a `?freeze=<t>` regression seam:

```css
@media (prefers-reduced-motion: no-preference) {
  @view-transition {
    navigation: auto;
  }

  .tactile-btn:active {
    transform: scale(0.97);
  }
}

.shared-title {
  view-transition-name: vt-item-title;
}
```

```ts
export function mountCanvasScene(
  canvas: HTMLCanvasElement,
  renderFrame: (ctx: CanvasRenderingContext2D, t: number, dt: number) => void,
): () => void {
  const ctx = canvas.getContext('2d');
  if (!ctx) return () => {};

  const params = new URLSearchParams(location.search);
  const freezeRaw = params.get('freeze');
  const freezeT = freezeRaw !== null ? Number(freezeRaw) : Number.NaN;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const resize = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const rect = canvas.getBoundingClientRect();
    canvas.width = Math.max(1, Math.round(rect.width * dpr));
    canvas.height = Math.max(1, Math.round(rect.height * dpr));
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  };

  resize();
  if (Number.isFinite(freezeT) || reduced) {
    renderFrame(ctx, Number.isFinite(freezeT) ? freezeT : 0, 0);
    return () => {};
  }

  let raf = 0;
  let visible = false;
  let t = 0;
  let last = performance.now();

  const stop = () => {
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
  };
  const tick = (now: number) => {
    const dt = Math.min((now - last) / 1000, 0.05);
    last = now;
    t += dt;
    renderFrame(ctx, t, dt);
    raf = requestAnimationFrame(tick);
  };
  const sync = () => {
    if (visible && !document.hidden && !raf) {
      last = performance.now();
      raf = requestAnimationFrame(tick);
    } else if (!visible || document.hidden) {
      stop();
    }
  };

  const io = new IntersectionObserver(([entry]) => {
    visible = Boolean(entry?.isIntersecting);
    sync();
  });
  io.observe(canvas);
  document.addEventListener('visibilitychange', sync);
  window.addEventListener('resize', resize);

  return () => {
    stop();
    io.disconnect();
    document.removeEventListener('visibilitychange', sync);
    window.removeEventListener('resize', resize);
  };
}
```

## 7. Surface-scoping ADR outline

Save under `docs/adr/NNNN-scope-motion-tooling-by-surface.md` (with `docs-architect`):

- **Context:** list every surface in the repo (static stills, review hub, marketing site,
  vertical reels, explainers) and why mixing engines adds bundle/determinism cost.
- **Decision:** one table naming the single permitted tool per surface plus explicitly
  unadopted libraries.
- **Consequences:** dependency boundaries, licensing checks (for example Remotion Company
  License threshold) and when to supersede the ADR.
