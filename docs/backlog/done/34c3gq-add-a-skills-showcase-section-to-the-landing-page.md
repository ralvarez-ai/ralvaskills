---
title: Add a skills showcase section to the landing page
priority: p2
section: landing
topics:
    - landing
    - visuals
related:
    - ralvaskills#h0ndea
---
Added `#showcase` to the landing page between Catalogue and Tools: nine live vignettes (d2-architect, sql-architect, brand-identity-designer, motion-designer, manim-architect, remotion-architect, ci-cd-architect, ros2-architect, app-reviewer) on a dark 3D stage. Each vignette is a hand-drawn sample output rendered in React/SVG/CSS, labeled sample outputs; no screenshots and no new dependency.

Effects: pointer-driven perspective tilt and spotlight, per-card 3D hover lift, a CSS 3D wireframe cube, stacked schema cards, SVG dash flows, a conic LiDAR sweep, easing tracks and a timeline playhead. Motion runs only while the stage is in view and `has-motion` is set; a Pause motion button freezes it; reduced motion and JS-off show the static picture. The section rail and nav include Showcase; counts come from `catalog.json` (82 skills, 16 domains).

Files: `site/src/sections/Showcase.tsx`, `site/src/styles/showcase.css`, `site/src/App.tsx`, `site/src/data/site.ts`, `site/src/styles/index.css` (commit `571c748`). `task site:check` passes (axe at 8 combinations, overflow, JS off, films).

Not covered: Firefox/Safari, touch tilt, forced-colors and screen-reader runs (tracked in h0ndea). The vignettes are illustrative, not captures (ydw649 still owns real captures if wanted).
