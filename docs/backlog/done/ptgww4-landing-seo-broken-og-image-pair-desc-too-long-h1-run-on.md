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

Progress (2026-12-26): Done — added `og:image` (`https://skills.ralva.dev/og.png`),
added `og:site_name` (`rsk`), trimmed meta/og description to 129 chars in
`site/index.html`, and generated `dist/sitemap.xml` in `site/scripts/prerender.mjs`.
Remaining — H1 line spacing in `site/src/sections/Hero.tsx` (lines 202–212) and
canonical/`og:url` (gated on `homelab#0q9d5z`). Also note `site/src/sections/Hero.tsx`
uses block spans that render without whitespace in text extraction; kept scoped to
clean files pending a full `site:build` run with `NODE_AUTH_TOKEN`.

Done (2026-12-26): Added spaces between H1 `.agent-hero__line` spans in
`site/src/sections/Hero.tsx` so extracted text reads `"Your agent asks. You approve. rsk installs."`.
Verified `cd site && pnpm lint && pnpm typecheck && pnpm build` (0 errors;
`dist/index.html` has 130-char description, `og:image`, `og:site_name="rsk"`,
spaced H1 text, and `dist/sitemap.xml` lists `https://skills.ralva.dev/`).
Canonical/`og:url` remains tracked externally by `homelab#0q9d5z`.
