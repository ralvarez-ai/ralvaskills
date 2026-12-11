---
status: active
project: ralvaskills
date: 2026-12-11
related:
  - ../skills/quality/test-designer/SKILL.md
  - ../skills/quality/test-designer/LANGUAGES.md
  - backlog/pending
---

# Test sweep across the active repos

## Goal

Apply the test-designer method to every active repo and library, one at a time, in depth: classify tiers, measure the
coupling signals, fix what the signals point at, verify, commit per logical change. The method lives in the skill; this
file tracks which repos are done.

## Scope

Active = a commit in the last 60 days (since 2026-10-12) and tracked test files. Excluded:

- Vendored copies inside a repo (`vendor/plc-platform`, `vendor/blackboard`, `third-party/*`, `.cache/repos/*`).
- Clones and worktrees of the same remote (the `private-repo-*` family, `*.wt`).
- Benchmark run output and upstream libraries (`commit0-harbor` `jobs/` and `.cache/`).
- Repos with zero tests: they need a test plan, not a sweep (listed at the end).

## Order

Largest product suites first, then libraries (shared code multiplies the effect of a fix), then tools.

## Per-repo procedure

1. Scan: `bash skills/quality/test-designer/RECIPES.md` section 7 script, plus the language checks in LANGUAGES.md.
2. Map tiers by path and runner config; record command and CI job per tier.
3. Judge the top offenders per signal: keep, merge, move tier, delete.
4. Fix in small commits: builders from the generated model, shared mocks and render helpers, shared constants, sleeps
   replaced by signals, lint-as-test moved into the linter.
5. Verify: typecheck, lint, the repo's full suite, and a mutation check on any test that changed behaviour.
6. Record the result below. Commit only with the owner's go-ahead for each commit.

## Tracker

| Repo | Tests | Status | Notes |
|---|---|---|---|
| ralvarez-studio/private-repo (web) | ~4.2k cases | pass 2 committed | feat/label-required: queue/iteration, evolution and colour builders committed; open: router mocks (8zcy0a), slow suites (d5lm7r) |
| ralvarez-studio/private-repo (web) | ~1.8k cases | pass 2 committed | feat/backlog-sync: sweep and dedupe committed; open: popstate (k9d4xm), PlcPanel check (2rv8sn), casts (q5ryz5) |
| ralvarez-apps/ralvafi | 592 files | pass 2 committed | test/sweep-sleeps: sleeps and migration/MCP helpers committed; open: landing decision (w1ng5e), gRPC e2e failure (p6t3qf) |
| teamvoltimor/vtitan | 369 files | blocked | no pixi env; needs approval and scope (7hb2wd) |
| ralvarez-studio/private-repo | 413 files | pending | |
| ralvarez-studio/private-repo | 305 files | pending | |
| ralvarez-studio/private-repo | 290 files | pending | |
| ralvarez-studio/private-repo | 245 files | pending | |
| ralvarez-studio/private-repo | 242 files | pending | |
| ralvarez-go/identity | 228 files | pending | Go; 9 sleep files |
| ralvarez-go/lib | 203 files | pending | Go; 13 sleep files |
| ralvarez-studio/private-repo | 203 files | pending | |
| ralvarez-studio/private-repo | 195 files | pending | |
| ralvarez-studio/planttalk-components.palette | 192 files | pending | |
| ralvarez-studio/private-repo | 182 files | pending | |
| ralvarez-edu/uns-platform | 179 files | pending | Go and web; fixed sleeps in integration tests |
| ralvarez-studio/private-repo | 177 files | pending | likely a copy of the above; confirm before sweeping |
| ralvarez-studio/private-repo | 162 files | pending | also in libraries/ralvarez-studio, confirm which is canonical |
| ralvarez-studio/private-repo | 147 files | pending | |
| ralvarez-ts/ui-release | 137 files | pending | the component library; shared by the apps |
| ralvarez-studio/private-repo | 123 files | pending | |
| repuestos-edge/repuestos-edge-insiders | 105 files | pending | |
| ralvarez-studio/private-repo | 102 files | pending | |
| ralvarez-apps/ralvapass | 101 files | pending | |
| ralvarez-ai/ralvaskills | 96 files | pending | the skill registry itself; Go |
| ralvarez-apps/ralvagym | 89 files | pending | |
| ralvarez-studio/private-repo | 84 files | pending | |
| ralvarez-studio/private-repo | 65 files | pending | |
| ralvarez-apps/ralvasend | 64 files | pending | |
| ralvarez-studio/private-repo | 53 files | pending | |
| ralvarez-apps/ralvadocket | 41 files | pending | |
| ralvarez-studio/private-repo | 41 files | pending | |
| ralvarez-apps/autoreports | 38 files | pending | |
| ralvarez-studio/private-repo | 36 files | pending | Python |
| ralvarez-studio/private-repo | 35 files | pending | |
| ralvarez-studio/private-repo (second remote) | 32 files | pending | confirm duplicate |
| ralvarez-studio/private-repo | 29 files | pending | |
| ralvarez-studio/private-repo | 25 files | pending | |
| ralvarez-studio/private-repo | 23 files | pending | |
| ralvarezdev/ralvarez.dev-lint | 22 files | pending | |
| ralvarez-go/notifier | 20 files | pending | Go |
| ralvarez-apps/autobacklog | 19 files | pending | |
| ralvarez-studio/private-repo | 19 files | pending | |
| ralvarezdev/kaucrow | 19 files | pending | |
| ralvarez-studio/private-repo | 18 files | pending | |
| ralvarez-studio/private-repo | 18 files | pending | |
| ralvarez-studio/private-repo | 17 files | pending | |
| ralvarez-go/finance | 15 files | pending | Go |
| ralvarez-studio/private-repo | 14 files | pending | |
| ralvarez-studio/private-repo | 13 files | pending | |
| ralvarez-studio/private-repo | 13 files | pending | |
| ralvarez-studio/private-repo | 11 files | pending | |
| ralvarez-studio/private-repo | 8 files | pending | Python |
| ralvarez-studio/private-repo | 8 files | pending | Python |
| ralvarez-ts/charts | 7 files | pending | |
| ralvarez-studio/private-repo | 7 files | pending | Python |
| ralvarez-apps/ralvaledger | 6 files | pending | thin |
| ralvarez-studio/private-repo | 5 files | pending | |
| ralvarez-go/repokit | 3 files | pending | Go |
| ralvarez-ts/tokens | 3 files | pending | |
| ralvarez-go/stylekit | 2 files | pending | Go |
| ralvarez-apps/wro-fe-2027 | 2 files | pending | |
| ralvarez-studio/commit0-harbor-cleanup | 2 files | pending | confirm whether it is a clone of commit0-harbor |
| ralvarez-apis/contracts | 1 file | pending | generated? |
| ralvarez-infra/go-vanity | 1 file | pending | |
| private-repo, -cooperbench-harbor, -fashion-mnist, -plc-memories, -sparkov, -vtscada-testing | 1 file each | pending | likely benchmark or notebook stubs; confirm |
| projects/ralvarezdev/cv, projects/ralvarezdev/skills, teamsteelbot/klevor | 1–3 files | pending | |

Confirm-first items are repos whose remote or contents may duplicate another; sweep the canonical one only.

## No tests yet

ralvarez-go/uns, ralvarez-apis/uns-contracts, ralvarez-infra/homelab, ralvarez-studio/private-repo,
private-repo, private-repo, private-repo,
private-repo, private-repo, private-repo,
ralvarezdev/cdg, ralvarezdev/m2p, ralvarezdev/ralvautils, ralvarez-edu/uns-thesis, ralvarez-ai/opencode,
ralvarez-ai/claude, ralvarez-ai/remote-claude-code. Decide per repo whether it needs tests at all.

## Log

- 2026-12-11: scan of the list above; coding-agents web and plc-workbench web started. Coding-agents has the router
  migration and the job builder committed; the Layout helper and the shared-constants change are pending.
- 2026-12-11: three parallel sweeps (plc-workbench, ralvafi, vtitan) blocked by the context-mode 2.1.5 subagent hook. Plugin updated to 2.2.14; restart pending. Backlog item "Relaunch the three repo sweeps after the context-mode update" (p1) tracks the rerun.
- 2026-12-11: relaunch done (item moved to backlog/done). plc-workbench and ralvafi sweeps reported; vtitan blocked (item 7hb2wd).
- 2026-12-11: duplication pass on all three repos. Shared builders, helpers and media constants committed on each repo's branch. Commits are listed in the table notes; none pushed.
- 2026-12-11: open decisions and follow-ups are backlog items: k9d4xm, 2rv8sn, p6t3qf, w1ng5e, 8zcy0a, d5lm7r, 7hb2wd, and the existing q5ryz5 and v6jkgt.

## Sweep prompt (current)

Use for each repo in a new session. Keep the same rules every time.

```
Run the test-designer sweep on <repo path>, branch <branch>.
Read: skills/quality/test-designer/SKILL.md and LANGUAGES.md (ralvaskills), the repo's AGENTS.md/CLAUDE.md, and the last 15 commits (style).
Scan first: record before counts (test files, cases per tier, call-count asserts, own-module mocks, fixed waits, casts, duplicated blocks via /tmp/plcw-tools/dupes.py).
Literals: run /tmp/plcw-tools/literals.py <src> <exts>; for each repeated value, first check the production code for an existing constant, enum or type (grep exports) and reuse it; add a test constant only when none exists.
Casts: count `as unknown as` in test files before and after; replace with builders from the generated types.
Fix in small logical changes: builders and fixtures in the repo's test helpers; enums and generated types instead of string literals; shared render/mock helpers instead of copies; no helper for one use; no new duplication.
Verify each change set: the repo's typecheck (tsc -b for TypeScript), lint on touched files only, touched tests. Mutation-check any test whose behaviour changed (revert with git checkout of that file, confirm clean tree). Full suite once at the end.
Rules: stage only changed files by explicit path. Never git add -A. Do not commit or push without a per-commit go-ahead. Never run a formatter with --write on the whole src. Never raise a timeout or add a retry to hide a flake. Stay inside the repo.
Report in caveman style, under 400 words: result line; before/after counts; test results with counts; files changed; proposed commit subjects (50 characters max, imperative, no AI trailer); blockers.
```
