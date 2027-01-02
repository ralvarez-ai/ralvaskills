---
title: Publish shared Renovate, Biome, and Stylelint config presets
priority: p3
section: tech-debt
topics:
    - tooling
    - renovate
    - biome
    - stylelint
---
114-repo duplication audit 2027-01-01 found widespread config drift:

- `renovate.json`: 41 repos, 26 variants -> shareable Renovate preset
- `biome.json` / `web/biome.json` / `site/biome.json`: 8-11 repos, 7-11 variants -> Biome `extends` preset
- `site/stylelint.config.mjs` / `web/stylelint.config.mjs`: 5-9 repos, all drifted -> shared Stylelint preset
