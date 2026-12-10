---
title: 'web-app-reviewer: capture.py misses clipped overflow and forces reduced motion'
priority: p2
section: ralvaskills
topics:
    - web
    - web-review
---
## Why

The overflow check compares scrollWidth only, so overflow-x: clip on the body hides real overflow. Reduced motion is always on, so motion cannot be reviewed. A wrong ready selector shows only as NOT CAPTURED.

Also: --axe fails on a page with a content security policy, since the script is injected without bypass_csp.

Also seen: one ready selector for all widths fails where phones render cards instead of a table; a blocked external font request can hang a capture; theme_key cannot write a JSON value.

## Done when

Element edges are checked against the viewport, reduced motion is a manifest option, and a missed ready selector names the selector.

From the web review of 2026-12-09.
