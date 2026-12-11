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
| ralvarez-studio/private-repo (web) | ~4.2k cases | in progress | builders, Layout helper, router migration, constants pilot |
| ralvarez-studio/private-repo (web) | ~1.8k cases | in progress | sleeps removed, layout task, history waits |
| ralvarez-apps/ralvafi | 592 files | pending | Go; call-assert and sleep findings from first pass |
| teamvoltimor/vtitan | 369 files | pending | Python; 28 sleep files, hardware scripts named test_* |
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
