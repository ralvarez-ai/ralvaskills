---
title: 'Decide P3 skills catalogue ADRs, bundles, and remaining script tests'
priority: p3
section: ralvaskills
topics:
    - skills
    - adr
    - owner-decision
---
Follow-ups left intentionally open by the 2027-01-01 skills review (53 skills updated, 9 script test suites added, `docs/TOKEN_COUNTS.md` regenerated). None of these were applied directly because they rename, delete, or move published registry keys or change `site/scripts/gen-data.mjs` invariants (`bundles.length === 17`, disk == live index):

- **Merge `aeo-reviewer` into `seo-reviewer`?** #1 duplicate pair in the catalogue (near-identical 47-line `SKILL.md` shape and Python audit helpers). Requires an ADR, `registry/aliases.toml` entry, and `registry/index.json` deprecation (scripts must stay tarball-self-contained).
- **Structural renames / moves / splits:**
  - Rename `mockup-architect` -> `mockup-kit` or `mockup-standards` (lacks stack prefix).
  - Move `storybook-architect` from `frontend/` to `frameworks/`.
  - Split `ui-ux-architect/{IDE,AI_UX}.md` into standalone skills.
  - Decide whether to add a `media/` category for presentation/video/brand skills currently under `frontend/` (`demo-deck-designer`, `demo-script-designer`, `explainer-designer`, `narration-writer`, `brand-identity-designer`, `svg-designer`, `social-post-designer`).
- **Bundles (`internal/config/catalog.toml`):** resolve missing `llm-app` refs (`llm-app-architect`, `agent-architect`) and decide bundles for the 40 unbundled skills (see also `k2v7dq`).
- **Cross-skill `buf` version drift:** harmonize `go-architect` (`1.73`), `connectrpc-architect` (`1.71`), and `protobuf-architect` / `event-driven-architect` (`1.69`) against the current upstream release.
- **Remaining untested skill scripts:** `app-reviewer/scripts/audit_web_source.py` + `check-css.mjs`, `notify-on-finish/scripts/notify-on-finish`, `token-economy/scripts/audit.sh`, `mockup-architect/scripts/snapshot.py`, `manim-architect/scripts/contact_sheet.py`.
- **Pre-existing publish note:** `skills/**` changes from the 2027-01-01 pass (53 skills) auto-publish on the next push to `main`.

Done when each ADR decision is accepted or rejected, accepted changes land with aliases and updated `gen-data.mjs` counts, and the remaining script tests are added.
