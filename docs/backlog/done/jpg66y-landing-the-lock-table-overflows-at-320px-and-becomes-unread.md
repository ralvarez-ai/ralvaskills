---
title: 'Landing: the lock table overflows at 320px and becomes unreadable'
priority: p2
section: landing
topics:
    - landing
    - web-review
---
## Why

The page is 387px wide on a 320px screen, and the cells that spill past the panel sit on the page background (axe reports contrast failures in light theme). The verify gate only tests 390 and 1440.

## Done when

No horizontal scroll at 320px, contrast passes, and the gate covers 320px.

From [the site review](../../reviews/2026-12-09-web-review-site.md).
