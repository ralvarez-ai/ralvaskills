---
title: 'Remove or use the no-test dead internals'
priority: p3
section: ralvaskills
topics:
    - ralvaskills
---

`joinKeys`, `catalog.ExcludePersonal`, `TargetScope.String`, `skill.ParseVersion`, `Version.String/Compare/Before/After`, `ui.Dim`. Check `Stringer`/formatting first; then add `deadcode:check` to CI (the `deadcode` task exists, but no gate)

**2026-12-17: done.** `deadcode -test ./...` now reports nothing: the only unreachable function was `git.Clone`, removed. The other listed symbols are reachable from tests or gone. The `deadcode:check` gate is wired into the Check site workflow after Lint, with deadcode installed at the mise-pinned v0.53.0.
