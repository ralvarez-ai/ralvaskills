---
title: Rename the Taskfile tasks to the estate names
priority: p3
section: ralvaskills
topics:
    - tooling
---
A comparison of every active Taskfile on 2026-11-29 found 2 task name(s) here that differ from the estate's Taskfile names: module before verb (repo-tooling-architect `TASKFILE.md` §1) and one word per concept (§2, §3), with two estate choices of 2026-11-29 that override the skill's tables: `web` for the frontend (not `frontend` or `ui`) and `gen` for code generation (not `generate`):

- `deps` → `deps:check`
- `registry:generate` → `registry:gen`

Keep each old name one cycle as an alias with `desc: "Deprecated - use <new>"` (TASKFILE.md §7), and update every caller: CI workflows, `ci:local`, other tasks' `task:` calls, README, AGENTS.md and docs.

**Done:** `task --list-all` shows the new names, the old ones only as deprecated aliases, and `git grep` finds no caller of an old name.

Done 2026-11-29: `registry:generate` → `registry:gen`. The bare `deps` updates dependencies and `deps:check` already exists with another job, so `deps` became `deps:update`, not `deps:check`. Both old names stay as deprecated stubs.
