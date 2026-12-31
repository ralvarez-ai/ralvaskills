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

- Run `rsk source add @android/skills --roots skills`, `rsk source trust @android/skills`, and `rsk source scan @android/skills` to verify paths, clashes, symlinks, and any needed `--roots`/`--exclude` flags.
- Confirm `ralvafi` and `repuestos-edge-insiders` are on `rsk >= 3.10.0`, install the winning `@android/skills` audit skills **unpinned**, and write dated reviews under each repo's `docs/reviews/` covering R8, ANR, bitmap memory, edge-to-edge, intent/JNI/permission security, testing setup, and Play Billing (where used).
- Add verified `android` / `android-audit` bundles to `internal/config/catalog.toml` and update the bundle-count assertion in `site/scripts/gen-data.mjs` and `AGENTS.md`.
- After the app reviews, fold any house-standard gaps plus an `@android/skills` §10 pointer into one `android-architect` version bump.
- Resolve the pre-existing `gen-data.mjs` mismatch (`postgres-scaling-architect` on disk but missing from `registry/index.json`) once CI publishes it, then re-run `pnpm --dir site data && pnpm --dir site build`.
