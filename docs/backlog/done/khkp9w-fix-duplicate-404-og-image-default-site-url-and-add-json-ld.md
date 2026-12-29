---
title: Fix duplicate 404 og:image, DEFAULT_SITE_URL, and add JSON-LD on rsk.ralva.dev
priority: p0
section: landing
topics:
    - seo
    - site
---
Live audit on `https://rsk.ralva.dev/` (2026-12-29):

- `site/index.html:18` hardcodes `https://skills.ralva.dev/og.png` (returns `404 text/html`), while `prerender.mjs` injects a second `og:image` pointing to `https://rsk.ralva.dev/og.png` (`200 image/png`).
- `site/scripts/prerender.mjs:6` still sets `DEFAULT_SITE_URL = 'https://skills.ralva.dev'`.
- Missing `application/ld+json` (`SoftwareApplication` / `SoftwareSourceCode`).

Remove the hardcoded `og:image` in `site/index.html`, update `DEFAULT_SITE_URL` to `https://rsk.ralva.dev`, and add `SoftwareApplication` JSON-LD.
