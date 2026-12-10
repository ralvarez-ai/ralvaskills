---
title: 'Landing: no content security policy'
priority: p3
section: landing
topics:
    - landing
    - web-review
---
## Why

public/_headers sets none; the inline theme script would need a hash.

## Done when

A policy is served that allows the theme script by hash.

From [the site review](../../reviews/2026-12-09-web-review-site.md).
