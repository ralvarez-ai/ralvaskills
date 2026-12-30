---
title: Verify or add og:image meta tag and apple-touch-icon on site/
priority: p3
section: landing
topics:
    - site
    - og
    - favicon
---
`site/index.html:18-20` declares `og:image:width`, `og:image:height`, and `og:image:alt` without an `og:image` meta tag in the template HTML (only `site/public/og.png` exists on disk). There is also no `apple-touch-icon.png`.

## Acceptance

- Confirm `og:image` is emitted at build time (or add it explicitly in `site/index.html` / prerender step) and verify with a built output check.
- Add `apple-touch-icon.png` (180x180 opaque) and link it in `site/index.html`.
