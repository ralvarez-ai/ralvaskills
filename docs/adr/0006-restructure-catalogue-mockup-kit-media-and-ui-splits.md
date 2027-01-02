---
adr: 6
status: accepted
date: 2027-01-01
project: ralvaskills
---

# Restructure catalogue: mockup-kit, media category, and UI splits

## Context

After the 2027-01-01 catalogue-wide review (Passes 1 and 2 across all 84 skills), four structural mismatches remained that required an ADR because they rename, move, or add published registry keys:

- `mockup-architect` carries no stack or protocol in its prefix and ships a mockup kit and checker (`pv-bar`, `check_mockups.py`, `snapshot.py`), violating the ADR 0002 suffix rule.
- `storybook-architect` targets Storybook 11 + Node tooling and belongs beside `remotion-architect`, `manim-architect`, and `reveal-js-architect` under `frameworks/`, not `frontend/`.
- `frontend/` held 14 skills, half of which produce presentations, video plans, narration, brand identities, SVGs, or social posts rather than web/app UI.
- `ui-ux-architect` carried two standalone niche domain guides (`IDE.md` and `AI_UX.md`) that bloated its total footprint past 100 KB and deserve their own discoverable entrypoints.
- `aeo-reviewer` and `seo-reviewer` share Python helper patterns, but merging them would break standalone consumers and add an alias migration when `app-reviewer` already links both cleanly.

## Options considered

- **Keep everything in place** - zero churn, but leaves `mockup-architect` misnamed, `frontend/` overloaded, and IDE/AI UX buried inside `ui-ux-architect`.
- **Merge `aeo-reviewer` into `seo-reviewer`** - reduces overlap, but breaks standalone installs and requires deprecating a live skill key for modest gain.
- **Targeted restructure with registry alias for `mockup-architect`** - fixes the misnamed key cleanly via ADR 0002's alias flow, groups non-UI creative skills under `media/`, moves `storybook-architect` to `frameworks/`, extracts `ide-ui-designer` and `ai-ux-designer`, and keeps `aeo-reviewer` separate. Chosen.

## Decision

1. **Keep `aeo-reviewer` separate** from `seo-reviewer`; both remain standalone tarball-self-contained skills linked from `app-reviewer §9`.
2. **Rename `mockup-architect` to `mockup-kit` (v2.0.0)** under `skills/frontend/mockup-kit/`, recording `mockup-architect = "mockup-kit"` in `registry/aliases.toml` (`[aliases]` and `[alias_since]`).
3. **Move `storybook-architect`** from `skills/frontend/storybook-architect/` to `skills/frameworks/storybook-architect/`.
4. **Create `skills/media/`** and move the 7 non-UI skills there: `brand-identity-designer`, `demo-deck-designer`, `demo-script-designer`, `explainer-designer`, `narration-writer`, `social-post-designer`, and `svg-designer`.
5. **Split `ui-ux-architect/{IDE,AI_UX}.md`** into two standalone skills under `skills/frontend/`: `ide-ui-designer` (v1.0.0) and `ai-ux-designer` (v1.0.0). `ui-ux-architect` keeps `AGENTIC_DESIGN.md` and links both new skills.
6. **Update `internal/config/catalog.toml`** to remove missing `llm-app-architect` and `agent-architect` references from `llm-app` and add 6 cohesive bundles (`backend`, `connectrpc`, `ts-web`, `web-review`, `static-site`, `video`), bringing the catalogue from 17 to 23 bundles.

## Consequences

- `rsk update` migrates existing `mockup-architect` pins automatically once the registry publishes `mockup-kit@v2.0.0` with the alias entry.
- The `frontend/` category now contains only web/app UI, planning, motion, and mockup skills; `media/` holds presentation, video, narration, brand, vector, and social skills.
- `ide-ui-designer` and `ai-ux-designer` are independently discoverable and installable without loading all of `ui-ux-architect`.
- `site/scripts/gen-data.mjs` and `AGENTS.md` update from 17 to 23 bundles; `gen-data.mjs` will pass after CI publishes `mockup-kit`, `ide-ui-designer`, and `ai-ux-designer` and updates `registry/index.json`.
- `.rsk/rsk.mod` and `.rsk/rsk.lock` stay unchanged until `rsk update` migrates them after publish.
