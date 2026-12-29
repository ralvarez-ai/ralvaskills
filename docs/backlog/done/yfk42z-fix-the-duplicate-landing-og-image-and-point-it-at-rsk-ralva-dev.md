---
title: Fix the duplicate landing og:image and point it at rsk.ralva.dev
priority: p3
section: landing
topics:
    - site
    - seo
---
`site/index.html:18` hard-codes `og:image` to `https://skills.ralva.dev/og.png`, while `og.png` is served by the landing itself at `https://rsk.ralva.dev/og.png`. `site/vite.config.ts` also injects an absolute `og:image` from `SITE_URL`, so the built page carries two `og:image` tags and the first points at the registry host that has no `og.png`.

Drop the hard-coded tag (or point it at the landing and let the Vite plugin own `SITE_URL`), keeping the width, height and alt tags. Done when the built `dist/index.html` has exactly one `og:image` that resolves to a 200 image on `rsk.ralva.dev`, and the site gate stays green.
