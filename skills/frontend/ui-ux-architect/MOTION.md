# Motion and smoothness

How the interface feels over time: animation, transitions, responsiveness and perceived speed. Part of [SKILL.md](SKILL.md) §7.

Smoothness is mostly not animation. An app that answers at once, never jumps and never blocks feels smooth with very little motion.

## 1. Budgets

| Measure | Target (75th percentile of real users) |
|---|---|
| Interaction to Next Paint (INP) | 200 ms or less |
| Largest Contentful Paint (LCP) | 2.5 s or less |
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

- **View Transitions API** for route and list changes as progressive enhancement; the app works without it. When a page pairs a root circular theme wipe with local list/filter reflows, tag local updates (`html[data-vt="local"] { view-transition-name: none; }`) so local transitions do not hijack the root snapshot.
- **Keep persistent elements still** (shell, header); move only what changes.
- **Enter and hide** (`display: none`, popovers, dialogs) can use `@starting-style` with `transition-behavior: allow-discrete`. An element removed from the DOM needs its exit run before removal.
- **Height to auto**: native `<details>::details-content` with `interpolate-size: allow-keywords` and `transition-behavior: allow-discrete` (disabled under reduced motion), or `grid-template-rows: 0fr` to `1fr` on small regions where broader fallback is needed.
- **Live counters & instrument highlights:** mechanical vertical-drum odometers render plain exact integers during SSR and reduced motion; cursor-tracking 1px specular border highlights (`mask-composite: exclude`, zero text blur, optional `<= 2.5deg` tilt) run on fine pointers only and hide under `prefers-reduced-motion: reduce` and `forced-colors: active`.

## 8. Reduced motion

`prefers-reduced-motion: reduce` removes movement, zoom, parallax and autoplay. A short opacity change may stay. Autoplaying motion is muted, and anything moving longer than 5 s can be paused (WCAG 2.2.2). Information must not depend on the animation having played, and nothing flashes more than three times a second.

## 9. Motion libraries

Start with the browser: CSS transitions, keyframes, scroll-driven CSS, the View Transitions API and WAAPI cover state changes, reveals and simple shared-element moves. Reach for a JavaScript library only when you need a multi-step sequence, coordinated shared layout or exits, gestures, or scroll-linked storytelling. One motion library per project, never two for the same job.

| Library | License | Excels at | Use for |
|---|---|---|---|
| **Motion** (`motion/react`) | MIT | First-class React 19: declarative `motion`/`m` components, `AnimatePresence` exits, `layout`/`layoutId` shared elements, gestures and drag, springs, `useScroll`/`useTransform`, `MotionConfig reducedMotion="user"`; also vanilla `animate()` and Vue. | Default for React sites and apps: item and list transitions, dialogs and sheets with enter/exit, shared-element moves, drag and layout changes. |
| **GSAP** (`gsap`) | GreenSock standard no-charge license (free for commercial use, not OSI) | Imperative timeline sequencing, `ScrollTrigger` scroll choreography, `SplitText`, `Flip`, `MorphSVG`, `MotionPath`; framework-agnostic; `@gsap/react` provides `useGSAP()`. Stable v3 today; v4 is in beta. | Bespoke landing-page hero films, scroll-driven stories and SVG morphing where the timeline itself is the point. Not for ordinary app UI states. |
| **anime.js** (`animejs`) | MIT | Lightweight vanilla engine with a small API: CSS/SVG/HTML/Canvas/WebGL/WebGPU, timelines, stagger, SVG drawing and a visual editor. No React layer. v5 shipped in December 2026 with breaking changes from v4. | Vanilla, SVG and creative demos or self-contained HTML when you can track the major. Wait for v5 to settle before betting on it. |

- **Final state first:** the markup carries the settled state; motion enhances it. Gate every hide or animate rule behind a motion class or a `motionAllowed()` check. Never pass `initial={{ opacity: 0 }}` on SSR-rendered `m.*` elements; gate client-only motion behind `mounted && motionAllowed()`.
- **Reduced motion:** honor `prefers-reduced-motion` with `MotionConfig reducedMotion="user"` or `useReducedMotion()`, `gsap.matchMedia()`, or an equivalent gate. Movement, zoom, parallax and autoplay go away; a short opacity change may stay.
- **Load and cleanup:** lazy-load the library below the fold or per route and keep it out of the entry chunk and off the LCP element (in React/Vite, wrap with `<LazyMotion features={loadFeatures} strict>` and dynamically import `domMax` outside the entry bundle); tree-shake named imports; dispose on unmount (`useGSAP()`, effect cleanup); measure the added gzip bytes against the page budget.
- **Behavior:** no scroll-jacking or altered wheel speed; animate `transform` and `opacity`; do not animate keyboard-driven actions that should feel instant.

## Review checks

| Check | How |
|---|---|
| Interactions answer at once | performance trace with 4x CPU throttle; look for tasks over 50 ms |
| No layout shift | load and interact on a slow network; record CLS |
| Animations hold frame rate | record while opening menus, dialogs and scrolling long lists |
| Rapid repeat does not break | toggle quickly, open and close mid-transition |
| Reduced motion is honored | emulate it and repeat the main flows |
| No `transition: all` | grep `transition-all` and `transition: all` |
