---
title: 'Landing SEO: broken og:image pair, desc too long, h1 run-on'
priority: p2
section: landing
---
2026-12-18 SEO audit of `site/dist/index.html`:
- Head declares `og:image:width`/`og:image:height` but no `og:image` URL - no social preview renders anywhere. `og.png` is in dist but unreferenced.
- Meta description is 199 chars; SERPs truncate near 160 - trim.
- `og:site_name` missing.
- H1 hero lines concatenate to "Your agent asks.You approve.rsk installs." in text extraction (missing spaces between lines).
- No canonical/og:url (gate: `homelab#0q9d5z`), no sitemap.xml.

Work: add the og:image URL; trim the description; add og:site_name; fix h1 text spacing; add sitemap via the ralvafi prerender pattern (`ralvarez-apps/ralvafi/site/scripts/prerender.mjs:43-66`).
