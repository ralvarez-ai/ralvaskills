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
- **Playwright capture test:** `app-reviewer/tests/test_capture.py` needs Chromium installed (`chromium_headless_shell`) to run; all 14 skills with `scripts/` now have `tests/`.
- **Note:** Pass 2 fixed the `buf`, `uv`, `pytest`, `pytest-asyncio`, `axe-core`, `tailwindcss`, `node`, `PgBouncer`, and `Debezium` version drift (verified 2027-01-01) and all 6 previously untested scripts.

Done when each ADR decision is accepted or rejected and accepted changes land with aliases and updated `gen-data.mjs` counts.

Completed 2027-01-01 (ADR 0006):

- Kept `aeo-reviewer` separate from `seo-reviewer`.
- Renamed `mockup-architect` -> `mockup-kit` (v2.0.0) with `[aliases]` + `[alias_since]` entries in `registry/aliases.toml`.
- Moved `storybook-architect` to `skills/frameworks/`.
- Created `skills/media/` and moved 7 non-UI skills there (`brand-identity-designer`, `demo-deck-designer`, `demo-script-designer`, `explainer-designer`, `narration-writer`, `social-post-designer`, `svg-designer`).
- Split `ui-ux-architect/{IDE,AI_UX}.md` into `skills/frontend/ide-ui-designer/` (v1.0.0) and `skills/frontend/ai-ux-designer/` (v1.0.0).
- Updated `internal/config/catalog.toml`, `site/scripts/gen-data.mjs`, `AGENTS.md`, and `rsk-guide/REFERENCE.md` to 23 bundles (removed missing `llm-app` refs; added `backend`, `connectrpc`, `ts-web`, `web-review`, `static-site`, `video`).
