---
title: Extend brand-identity-designer with icon padding, 16u optical cut, Android monochrome and head-link checklist
priority: p2
section: ralvaskills
topics:
    - skills
    - brand
    - favicon
---
Cross-app favicon audit showed `brand-identity-designer` already covers dark-tab SVG favicons, explicit hex fills (no `currentColor` on standalone masters), opaque `apple-touch-icon`, and maskable 80% safe zones — no new public brand skill is needed. A small surgical update closes the remaining gaps:

- Require optical breathing-room padding on **non-maskable** `apple-touch-icon` and `pwa-192`/`512` icons (not just maskable), and warn against flush dark-on-dark tiles (`rx="0"`, 0 padding) disappearing on dark tabs.
- Add a **16-unit integer optical cut** rule for crisp 16/32 px favicon rasters (avoid `.5` coords in 24u masters bleeding into anti-aliased PNGs).
- Add Android 13+ `ic_launcher_monochrome.xml` alongside adaptive foreground/background.
- Add a compact HTML `<head>` wiring checklist: `favicon.svg`, PNG/`.ico` fallback, `apple-touch-icon` link, `manifest`, light+dark `theme-color` media queries, consistent `og.png`, and external CSP-safe `/theme-init.js`.
