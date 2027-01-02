# Motion and smoothness

How the interface feels over time: animation, transitions, responsiveness and perceived speed. Part of [SKILL.md](SKILL.md) §7.

Smoothness is mostly not animation. An app that answers at once, never jumps and never blocks feels smooth with very little motion.

## 1. Budgets

| Measure | Target (75th percentile of real users) |
|---|---|
| Interaction to Next Paint (INP) | 200 ms or less |
| Largest Contentful Paint (LCP) | 2.5 s or less (interactive web apps; static landing pages target 1.5 s or less in [landing-page-designer](../landing-page-designer/REFERENCE.md#ship-bar-skillmd-section-8)) |
| Cumulative Layout Shift (CLS) | 0.1 or less |
| Frame time during animation and scroll | about 16 ms (60 fps) |
| Main-thread tasks | none over 50 ms during interaction |

Measure on a mid-range phone or with CPU and network throttling. A fast desktop hides everything.

## 2. When to animate

Animate to **explain a change**: where something came from, where it went, what is connected, that input was received. Do not animate decoration in a work tool, anything the user does hundreds of times a day, or keyboard-driven actions that should feel instant.

## 3. Timing and easing

| Change | Duration | Easing |
|---|---|---|
| Hover, press, toggle | 100 to 150 ms | ease-out |
| Popover, menu, tooltip | 120 to 200 ms | ease-out in, ease-in out |
| Dialog, sheet, panel | 200 to 300 ms | ease-out in, ease-in out |
| In-place move or resize | 150 to 250 ms | ease-in-out |

- **Exits are faster than entrances** and travel less.
- **Small distances**: 4 to 12 px of movement plus a fade is enough. Scale from 0.95, never from 0.
- **Grow from the trigger**: set `transform-origin` toward the control that opened it.
- **Duration and easing are tokens.** Springs suit drag and gesture work; keep overshoot low in tools.
- **Stagger sparingly**: first load only, total under about 400 ms.

## 4. Performance rules

- **Animate `transform` and `opacity`.** Animating width, height, top or margin recalculates layout every frame.
- **Never `transition: all`.** Name the properties.
- **Prefer CSS** to JavaScript for simple states; use `requestAnimationFrame` for per-frame work.
- **Interruptible**: a transition reverses from where it is when the user changes their mind. CSS transitions do this; keyframes do not.
- **Never block input** while animating.
- **`will-change`** only on an element that measurably stutters.
- **Large blurs, filters and `backdrop-filter`** are costly on big areas; test them on a phone.

## 5. Responsiveness

- **Press feedback in the same frame** (`:active`, a small scale such as 0.96 to 0.98).
- **Optimistic updates** for reversible, likely-to-succeed actions; roll back visibly with a reason on failure.
- **Keep the old content while fetching the new** (stale while revalidating) instead of blanking to a spinner.
- **Do not flash loaders**: delay about 300 ms; once shown, keep it long enough to read.
- **Yield on heavy work**: split long tasks, mark non-urgent renders as transitions, move parsing and computation to a worker.
- **Debounce the request, not the keystroke**: the field updates at once; ignore out-of-order responses.
- **Virtualize long lists**; use `content-visibility: auto` for long static pages.
- **Prefetch on intent** (hover, focus, viewport) for likely next routes.

## 6. Scrolling and gestures

- **Do not take over the scroll.** No scroll-jacking or altered wheel speed.
- **Passive listeners**, or `IntersectionObserver` and scroll-driven CSS instead of scroll handlers.
- **`overscroll-behavior: contain`** in sheets and inner panels so the page behind does not move.
- **Gestures follow the finger**, settle by velocity and have a button equivalent.
- **Restore scroll position** on back.

## 7. Page and layout transitions

- Use View Transitions, `@starting-style`, native `<details>::details-content`, odometers and fine-pointer specular highlights as progressive enhancements that keep persistent shell chrome still.
- Implementation rules (scoping local `data-vt="local"` updates, SSR safety, Canvas 2D lifecycle, reduced-motion gates and instrument polish) live in [motion-designer/PATTERNS.md](../motion-designer/PATTERNS.md).

## 8. Reduced motion

`prefers-reduced-motion: reduce` removes movement, zoom, parallax and autoplay. A short opacity change may stay. Autoplaying motion is muted, and anything moving longer than 5 s can be paused (WCAG 2.2.2). Information must not depend on the animation having played, and nothing flashes more than three times a second.

## 9. Motion libraries

Start with CSS transitions, WAAPI and browser-native transitions before adding a package. Use at most one motion library per project, lazy-loaded off the entry chunk and gated behind reduced-motion checks. Surface-to-tool selection (`motion/react`, `GSAP`, `anime.js`), license notes, SSR rules and exact versions live in [motion-designer](../motion-designer/SKILL.md) and [motion-designer/STACK.md](../motion-designer/STACK.md).

## Review checks

| Check | How |
|---|---|
| Interactions answer at once | performance trace with 4x CPU throttle; look for tasks over 50 ms |
| No layout shift | load and interact on a slow network; record CLS |
| Animations hold frame rate | record while opening menus, dialogs and scrolling long lists |
| Rapid repeat does not break | toggle quickly, open and close mid-transition |
| Reduced motion is honored | emulate it and repeat the main flows |
| No `transition: all` | grep `transition-all` and `transition: all` |
