---
title: Upgrade seo-reviewer audit checks and live-probe guidance
priority: p1
section: ralvaskills
topics:
    - seo
    - skill
---
Findings from auditing all active sites (2026-12-29):

1. `scripts/audit_seo.py`:
   - Detect duplicate head tags (`og:*`, `description`, `twitter:card`, `canonical`) instead of silently keeping only the first via `setdefault` (`defect` when values differ, `warn` when identical).
   - Warn when `og:image` host differs from `canonical` host.
   - Check `sitemap.xml` for duplicate `<loc>` entries, exact URL matching against canonical (trailing slash), and indexable built subpages missing from the sitemap.
   - Respect `noindex` subpages (don't emit `defect: robots-noindex` or `canonical-missing`/`og-missing`/`twitter-card-missing`; flag `noindex-has-canonical` and `noindex-in-sitemap` instead) and `<meta http-equiv="refresh">` redirect stubs.
   - Validate `robots.txt` has at least one `User-agent:` directive and verify `Sitemap:` URLs are absolute and match the canonical host.
   - Check `twitter:image` when `twitter:card` is `summary_large_image`.
2. `SKILL.md`, `DIGEST.md`, `RECIPES.md`:
   - Update live probe recipe to extract and check every `og:image` URL from live HTML (not hardcoded `/og.png`).
   - Document Cloudflare managed `robots.txt` / Content Signals, subpath deployments with origin-root `robots.txt`, alias-domain `301` redirect checks, and `SITE_URL`-gated local dist vs live HTML comparison.
3. Bump version to `1.1.0` and extend `tests/test_audit_seo.py`.
