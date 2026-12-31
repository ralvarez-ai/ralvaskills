---
title: 'Landing AEO: add optional llms.txt and confirm AI-crawler policy'
priority: p3
section: landing
---
2026-12-31 `audit_aeo.py site/dist` check:
- `defect: 0`, `warn: 0`, `raw_word_count=3494`, `h1=1`, `has_main=true`, `jsonld_types=["SoftwareApplication"]`.
- `gap`: `llms-missing`, `llms-full-missing` (optional; Google Search ignores `llms.txt`).
- All AI bots currently inherit `allow` from `User-agent: *`.

Done means: decide whether to generate `site/public/llms.txt` (linking key docs, CLI reference, and `index.json`), confirm AI-crawler policy in `robots.txt` (training vs search vs user fetch), and verify live `/llms.txt` and `/robots.txt` via `aeo-reviewer`.

Done 2026-12-31: emitted `llms.txt` in `site/vite.config.ts` (`deployMeta`, gated on `SITE_URL`, using `VITE_REGISTRY_HOST` for the registry index link). `audit_aeo.py site/dist` reports `defect: 0, warn: 0, gap: 1` (`llms-full-missing` optional). `robots.txt` stays allow-all pending owner AI-crawler policy decision.
