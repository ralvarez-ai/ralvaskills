---
title: 'New skill: quality/aeo-reviewer'
priority: p3
section: ralvaskills
---
2026-12-31 audit across active projects found only `ralvarezdev/ralvarez.dev` publishes a site `llms.txt` (`src/pages/llms.txt.ts` -> `dist/llms.txt`), and only `quality/seo-reviewer` mentioned `llms.txt` (as a single optional note). No skill covered answer-engine optimization (AEO), `llms.txt` / `llms-full.txt` validation, AI-crawler `robots.txt` policy matrices, raw-HTML extractability, or provenance signals.

Added `quality/aeo-reviewer` (`v1.0.0`, standalone, exempt from `STACK.md`) mirroring `seo-reviewer`: propose-only audit procedure, `DIGEST.md`, sourced `RECIPES.md` (with `llmstxt.org`, OpenAI, Anthropic, Google Search Central, Apple, Perplexity, and Content Signals references plus templates and live probes), and stdlib `scripts/audit_aeo.py` with 12 unit tests. Cross-linked both ways with `seo-reviewer` (`1.1.0` -> `1.1.1`) and updated `docs/designs/2026-05-20-technical-specification.md`.

Done 2026-12-31: shipped v1.0.0 - `scripts/audit_aeo.py` (12/12 tests passing, zero warnings), `SKILL.md`/`DIGEST.md`/`RECIPES.md` validated, `go test -race ./internal/skill/` (75 passed), `registrygen --check` clean for `aeo-reviewer` (`v1.0.0`) and `seo-reviewer` (`v1.1.1`). Smoke test on `site/dist` exited 0 (`defect: 0, warn: 0, gap: 2` for optional `llms.txt`/`llms-full.txt`; 3,494 raw HTML words, `main`, `h1`, `SoftwareApplication` JSON-LD).
