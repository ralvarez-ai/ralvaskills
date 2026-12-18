---
title: 'New skill: quality/seo-reviewer'
priority: p3
section: ralvaskills
---
2026-12-18 estate SEO audit had no skill to lean on: `quality/app-reviewer` lists SEO as one audit area but ships no checklist (`skills/quality/app-reviewer/RECIPES.md:25`); `hugo-architect` and `nextjs-architect` only cover framework boilerplate, and the estate sites are vanilla Vite + Astro.

Proposal: `quality/seo-reviewer` - a dist-level SEO audit procedure: extract title/description lengths, canonical, og set (url/title/description/image, twitter:card), JSON-LD, h1 count/text, img alt, robots.txt, sitemap.xml; compare against `ralvarez.dev` (the only complete site) and the ralvafi prerender pattern; fixed report format. The one-off audit script from 2026-12-18 lives in `/tmp/opencode/seo-audit.py` (ephemeral - reimplement under the skill `scripts/`).

Owner confirmation required before creating (rsk rules: new skills are never guessed).

Done means: skill scaffolded per SPECS.md, validated, and used on one site as a smoke test.

Done 2026-12-18: shipped v1.0.0 - `scripts/audit_seo.py` with 19 tests, SKILL/RECIPES/DIGEST per SPECS.md, `app-reviewer` §9 points here. Smoke tests: ralvarez.dev 0 flags, ralvapass caught all 3 placeholder defects, ralvaskills caught the orphaned og:image pair, 199-char description and both h1 run-on signals.
