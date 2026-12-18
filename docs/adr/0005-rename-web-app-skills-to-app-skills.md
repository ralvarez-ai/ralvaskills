---
adr: 5
status: accepted
date: 2026-12-18
project: ralvaskills
---

# Rename the web-app skills to app skills

## Context

`web-app-planner` and `web-app-reviewer` now cover native mobile and desktop apps as well as websites and web apps. Their `PLATFORMS.md` and agentic design guidance handle size classes, safe areas, native screenshots and platform conformance, so the `web-` prefix misstates their scope. The published names are registry keys; the alias mechanism from [ADR 0002](0002-rename-ten-skills-with-registry-aliases.md) makes a rename resolvable without hand-editing consumer manifests.

## Decision

Rename both skills at a MAJOR version:

| Now | Becomes |
|---|---|
| `web-app-planner` | `app-planner` (2.0.0) |
| `web-app-reviewer` | `app-reviewer` (2.0.0) |

Keep their categories (`frontend/app-planner` and `quality/app-reviewer`) and add both old-to-new entries to `registry/aliases.toml` in the same commit as the directory move. The published index keeps the old entries as `deprecated`; `rsk update` resolves the aliases, rewrites `rsk.mod` and `rsk.lock`, and re-points the symlinks.

## Consequences

- Old manifests and pins keep resolving; consumers migrate on the next `rsk update`.
- This repository's manifest, lock and active docs move to the new names; historical changelog and backlog entries keep the old names.
- The two skills stay separate from `ui-ux-architect` and `mockup-architect`: planning, standards, mockup and review remain distinct stages with their own digests.
