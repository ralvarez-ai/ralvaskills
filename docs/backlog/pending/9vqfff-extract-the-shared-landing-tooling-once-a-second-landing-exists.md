---
title: 'Extract the shared landing tooling once a second landing exists'
priority: p3
section: landing
topics:
    - reuse
    - tooling
---
The gate (`verify.mjs`), the comparison tools, `CodeRegion`, the film engine and the Biome config will repeat across landing pages. Do not extract speculatively: when a second landing is built, list what is really duplicated and propose a shared package next to `@ralvarez-ts/tokens`; the owner decides. If a landing lives next to an application, audit which application components are portable first (no providers, router or state; no global CSS).

Done when the duplication is measured and the owner has accepted or rejected the extraction.

Progress (2026-12-26):
- Optional `@ralvarez-ts/ui-landing/motion`, `./motion/features`, and `./motion.css` exports are now implemented in `libraries/ralvarez-ts/ui/packages/landing/` (`ui#q4m8vx`, `motion` optional peerDependency, zero `motion/react` leak in `dist/index.js`, 89/89 Vitest tests passing) alongside the zero-dep `BezierWireOverlay`, `CopyBlock`, `CodeRegion`, `FilmControl`, `SectionHead`, and `Tag` primitives.
- Consumer sites (`ralvaskills`, `ralvafi`, `ralvasend`, `ralvapass`) can migrate off their local copies once `@ralvarez-ts/ui-landing@0.7.0` is published (`0.6.0` was already tagged at `7908f4e` with the zero-dep primitives).
