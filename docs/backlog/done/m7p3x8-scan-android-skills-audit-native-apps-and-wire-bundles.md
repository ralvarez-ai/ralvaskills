---
title: 'Scan @android/skills, audit native apps, and wire Android bundles'
priority: p2
section: ralvaskills
topics:
    - rsk
    - sources
    - android
related:
    - ralvaskills#a4k9m2
    - ralvaskills#g1zk6n
---
Remaining steps from the external skill sources rollout that need a connected terminal and access to the native app repos:

- [x] Run `rsk source add @android/skills`, `rsk source trust @android/skills`, and `rsk source scan @android/skills` (done 2026-12-31). **Catch:** `android/skills` has no `skills/` subdirectory — all **46 skills** live directly at `<category>/.../<skill>/SKILL.md` (0 symlinks, 0 submodules, 0 clashes). Re-added without `--roots skills` and verified `rsk resolve @android/skills/r8-analyzer`.
- [x] Audit `ralvafi` and `repuestos-edge-insiders` against all 10 `@android/skills` skills (done 2026-12-31). Reports written to `ralvafi/docs/reviews/2026-12-31-android-skills-audit.md` and `repuestos-edge-insiders/docs/reviews/2026-12-31-android-skills-audit.md`.
- [x] Add verified `android` / `android-audit` bundles to `internal/config/catalog.toml` and update the bundle-count assertion in `site/scripts/gen-data.mjs` and `AGENTS.md` (15 → 17).
- [x] Fold the 6 recurring house-standard gaps from both audits plus an `@android/skills` §10 pointer into `android-architect` v1.8.0 (SKILL.md + DIGEST.md, 2026-12-31).
- [x] Resolve the pre-existing `gen-data.mjs` mismatch (`postgres-scaling-architect` on disk but missing from `registry/index.json`) once CI publishes it, then re-run `pnpm --dir site data && pnpm --dir site build` (done 2026-12-31 after `Publish Registry [53064989261]`: `catalog.json <- 84 skills, 17 bundles, 620 releases, 16 domains`, `vite build` `853ms`, prerendered `117.1 KB`, and `rsk update --yes` updated `android-architect` `1.7.0 → 1.8.0` in both `repuestos-edge-insiders` and `ralvafi`).
