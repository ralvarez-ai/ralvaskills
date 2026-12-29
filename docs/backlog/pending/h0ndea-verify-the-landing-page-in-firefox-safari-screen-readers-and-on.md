---
title: 'Verify the landing page in Firefox, Safari, screen readers and on real devices'
priority: p2
section: landing
topics:
    - verification
    - accessibility
---
Only Chromium was run, with emulated viewports at DPR 1. Not covered: Firefox and Safari (the theme View Transition, `color-mix()` and the scroll-linked drift fall back or differ), NVDA, VoiceOver and Orca on the lanes and the live count, real phones and 400% zoom reflow, a Windows High Contrast run, and non-system fonts (system stacks only, as rendered on one Fedora machine).

Done when each is run or consciously skipped, with the findings in the design doc's "Not covered" list.

Update 2026-12-26: after adopting `motion/react` and modern CSS motion (`ralvaskills#8x4nrf`), also cover Firefox, Safari, screen readers, and real touch devices for CSS `animation-timeline` (`scroll()`/`view()`), scoped View Transitions (`--include personal` reflow), `@property` pointer spotlights, and `::details-content` / `interpolate-size` FAQ accordions.

Update 2026-12-26 (v2): after the Level-2 site centerpieces (`ralvaskills#v8m4rk`), also cover SVG `<animateMotion>` Bezier wire pulses, specular `mask-composite: exclude` border highlights, mechanical vertical-drum odometers, and the `/` catalogue search shortcut in Firefox, Safari, screen readers, and real touch devices.

Update 2026-12-29: the `#showcase` skills exhibit (`ralvaskills#34c3gq`) adds CSS 3D transforms (wireframe cube, schema stack, pointer tilt and hover lift), a conic-gradient LiDAR sweep, CSS/SVG loops, a Pause motion button, and `.has-motion`/`is-live` gating; cover those, the reduced-motion static state and forced-colors in the same matrix.
