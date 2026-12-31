---
title: 'Support qualified bundle refs, mobile signals, and source-chain landing section'
priority: p2
section: ralvaskills
topics:
    - rsk
    - sources
    - landing
related:
    - docs/designs/2026-12-31-external-skill-sources-and-bundles.md
    - docs/adr/0003-source-chain-and-reference-grammar.md
---
Implemented the in-repo half of the external skill sources design (`2026-12-31-external-skill-sources-and-bundles.md`):

- `internal/config/bundles.go`: decode TOML bundle `source` strings via `skill.SourceFromIdentity` (accepts `@owner/repo` and aliases while keeping `skill.Source.UnmarshalText` strict).
- `internal/install/resolve.go`: resolve declared bundle members via `chain.ByID` and warn with exact `rsk source add` / `rsk source trust` commands when missing.
- `internal/resolve/resolve.go`: render declared bundle members as `@owner/repo/name`.
- `internal/mcp`: added `language:kotlin` and `framework:android` detection (plus `build`/`.gradle` skip dirs) and read-only `suggested_sources` on `ProjectProfileOut` (`@android/skills`, `@kotlin/kotlin-agent-skills`).
- `site/`: added `SourceChain` interactive scenario switcher + upstream packs cards, comparison table in `Trade`, Android + Kotlin hero preset, and optional `external` bundle field.

Verified: `task cli:lint` (0 issues), `go test` clean (with `RSK_DIGEST_BUDGET=""`), `biome`/`stylelint`/`tsc`/`vite build`/`prerender`, and `node site/scripts/verify.mjs` (`ALL CLEAN`).
