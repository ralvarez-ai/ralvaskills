# Motion Designer - Recipes

CSS, SVG, sandbox and ADR skeletons referenced from [SKILL.md](SKILL.md).

## 1. Motion tokens and reduced-motion override (no `!important`)

Use a higher-specificity container attribute selector so both OS preference and an explicit
sandbox toggle drop travel without lint warnings:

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
  .stage .preview-card {
    animation-duration: 0.01ms;
    transition-duration: 0.01ms;
    transform: none;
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
and re-adding a CSS class after `void el.offsetWidth` in vanilla JS):

```css
.stage .preview-card[data-preset='chamfer-wipe'] {
  animation: chamfer-wipe var(--motion-slow) var(--ease-snap) both;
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

Normalize path length so every stroke animates with `0..1` offsets, and anchor inner shapes to
their own bounding box:

```css
.draw-line {
  stroke-dasharray: 1;
  stroke-dashoffset: 1;
  transition: stroke-dashoffset var(--motion-slow) var(--ease-enter);
}

.is-visible .draw-line {
  stroke-dashoffset: 0;
}

.logo-rotor {
  transform-box: fill-box;
  transform-origin: center;
  transition: transform var(--motion-base) var(--ease-snap);
}
```

Attach `pathLength="1"` to each `<path class="draw-line">` in the SVG markup.

## 4. Progressive scroll-driven reveal

Keep the settled visible state as the default so unsupported browsers never stall at
`opacity: 0`:

```css
@supports (animation-timeline: view()) {
  @media (prefers-reduced-motion: no-preference) {
    .reveal-card {
      animation: card-rise linear both;
      animation-timeline: view();
      animation-range: entry 0% cover 28%;
    }
  }
}

@keyframes card-rise {
  from {
    opacity: 0;
    transform: translate3d(0, 16px, 0);
  }
  to {
    opacity: 1;
    transform: translate3d(0, 0, 0);
  }
}
```

## 5. Surface-scoping ADR outline

Save under `docs/adr/NNNN-scope-motion-tooling-by-surface.md` (with `docs-architect`):

- **Context:** list every surface in the repo (static stills, review hub, marketing site,
  vertical reels, explainers) and why mixing engines adds bundle/determinism cost.
- **Decision:** one table naming the single permitted tool per surface plus explicitly
  unadopted libraries.
- **Consequences:** dependency boundaries, licensing checks (for example Remotion Company
  License threshold) and when to supersede the ADR.
