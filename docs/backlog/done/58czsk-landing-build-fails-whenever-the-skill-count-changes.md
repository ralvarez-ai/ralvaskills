---
title: Landing build fails whenever the skill count changes
priority: p1
section: landing
topics:
    - landing
    - web-review
---
## Why

site/scripts/gen-data.mjs asserts exactly 68 skills and 70 are on disk, so predev and prebuild exit 1. Related q4h7tz, which patched the same constant before.

## Done when

The count is derived from the tree and index, and adding a skill does not break the build.

From [the site review](../../reviews/2026-12-09-web-review-site.md).
