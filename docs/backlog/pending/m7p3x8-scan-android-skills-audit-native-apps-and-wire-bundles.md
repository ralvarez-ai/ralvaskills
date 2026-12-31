---
title: 'Scan @android/skills, audit native apps, and wire Android bundles'
priority: p2
section: ralvaskills
topics:
    - rsk
    - sources
    - android
related:
    - docs/designs/2026-12-31-external-skill-sources-and-bundles.md
    - docs/backlog/done/a4k9m2-support-qualified-bundle-refs-and-android-signals.md
    - docs/backlog/pending/g1zk6n-follow-ups-found-while-building-step-1f.md
---
Remaining steps from the external skill sources rollout that need a connected terminal and access to the native app repos:

- [x] Run `rsk source add @android/skills`, `rsk source trust @android/skills`, and `rsk source scan @android/skills` (done 2026-12-31). **Catch:** `android/skills` has no `skills/` subdirectory — all **46 skills** live directly at `<category>/.../<skill>/SKILL.md` (0 symlinks, 0 submodules, 0 clashes). Re-added without `--roots skills` and verified `rsk resolve @android/skills/r8-analyzer`.
- [x] Audit `ralvafi` and `repuestos-edge-insiders` against all 10 `@android/skills` skills (done 2026-12-31). Reports written to `ralvafi/docs/reviews/2026-12-31-android-skills-audit.md` and `repuestos-edge-insiders/docs/reviews/2026-12-31-android-skills-audit.md`.
- [x] Add verified `android` / `android-audit` bundles to `internal/config/catalog.toml` and update the bundle-count assertion in `site/scripts/gen-data.mjs` and `AGENTS.md` (15 → 17).
- [x] Fold the 6 recurring house-standard gaps from both audits plus an `@android/skills` §10 pointer into `android-architect` v1.8.0 (SKILL.md + DIGEST.md, 2026-12-31).
- [ ] Resolve the pre-existing `gen-data.mjs` mismatch (`postgres-scaling-architect` on disk but missing from `registry/index.json`) once CI publishes it, then re-run `pnpm --dir site data && pnpm --dir site build`.
