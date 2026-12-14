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
| ralvarez-studio/private-repo (web) | ~4.2k cases | pass 4, partial | feat/label-required: earlier builders and constants, timing assert (dab0f926), router migration 37 of 41 files (40bb70ad, 2c3736df, c48d9a9c, bd758323, 72cdd1f4, 2bb2c483, 811740b1; 3 left are another owner's route files). Open: slow suites (d5lm7r), parallel-load tests (v6jkgt), ExploreGraph layout change awaiting approval (e9ms2w) |
| ralvarez-studio/private-repo (web) | ~1.8k cases | pass 4 committed | feat/backlog-sync: cast pass, closed-view check, popstate test (158b4d5, 4eabc24, d30e839); casts, fixtures and ResizeObserver stub (7fe18a9..3da978a); vgbz2m closed via `678eefe` (`pnpm lint` clean). 4 casts kept with reasons; layout tests pass with PLC_LAYOUT_TESTS=1 (3 files, 40 tests) |
| ralvarez-apps/ralvafi | 592 files | pass 5 committed | test/sweep-sleeps: e2e fix (769ec9e2), request-enum drift test (1e607fe2), settings debounce clock (c3399fec), TS concurrency signals & fake timers (21d64263, 1dfa1ced), domain builders replacing casts 31 to 2 (b9851785), payment toast waits (0abf00bb), redundant count (ed77f3a); f0zdx5 closed (0 Go `time.Sleep`, 0 real TS `setTimeout` waits left; 234 web files / 1,292 pass). Open: call-count asserts (gjjqk0, 276 TS lines), layered dupes (1ne4aq), landing decision (w1ng5e) |
| teamvoltimor/vtitan | 369 files | triaged | pixi env installed (src/python); baseline 38 failed, 5 errors, lint 4456, typecheck 84; open: triage (v3hk8c) |
| ralvarez-studio/private-repo | 413 files | pass 3, partial | test/sweep-2026-12-14 from main: poll for state, one shared fake clock (8 clock copies to 3), release the web turn (33adce23..c2fec518). `test_live_variables.py` sleeps 6 to 1; full suite 4163 passed / 156 skipped; 3 mutants caught. Open: own-module `vi.mock('lib/api')` in 14 frontend files; 31 frontend model casts; 45 `# type: ignore` |
| ralvarez-studio/private-repo | 305 files | dropped | 2026-12-14: the worktree is gone from disk; the branch (`lint/modernise`) lives in the mando repo, so sweep it there if needed |
| ralvarez-studio/private-repo | 290 files | pass 2, partial | test/sweep-2026-12-12 from main: supervisor waits on run frames and batch signals (1a982e5, 50735f9). Sleep files 29 to 28. Open: 27 sleep sites need production or shared-fake changes, plus 14 Docker or live-server files that could not run here |
| ralvarez-studio/private-repo | 245 files | pass 6 committed | test/sweep-2026-12-14 from main: blind sleeps 7 files / 11 lines to 2 / 4 (cb307428..9e74f351), deadline-bounded polls kept. Full 27-module race suite pass; mutation checks caught 5 of 6 (KillSurvivors not proven, the kill lives in proc.Run). Open: sampler peak needs an injectable ticker (listed, not made) |
| ralvarez-studio/private-repo | 241 files | scanned, no sweep | 2026-12-12: 227 test files are the verification lab, whose sleeps are the measured variable, so kept. Template casts (4) need pnpm install to verify. README says edit only via the codex-atlas skill. Decide: mark lab out of scope, and whether to sweep template casts |
| ralvarez-go/identity | 228 files | pass 6 done | test/sweep-2026-12-12 from main: virtual time for jwks, oauth state and slow hashes; valkey TTL await; key lock queueing (4ec4ac6..29a3337). Remaining 4 `time.Sleep` files all run inside `synctest` virtual time; 99g814 closed; `task lint` 0 issues and `go test -count=1 ./...` passed all 47 packages (including `migrate`) at load 3.3 |
| ralvarez-go/lib | 203 files | pending | Go; 13 sleep files |
| ralvarez-studio/private-repo | 203 files | pass 1 committed | test/sweep-2026-12-14 from master: model casts 7 to 0 via a shared `runFixture` and typed team helper (9fd5b09); Go 998 pass in 49 packages, web 319 pass in 49 files; mutant caught. Kept: 4 sleeps that are bounded polls or synctest, 9 call-count asserts on callback props and boundary mocks |
| ralvarez-studio/private-repo | 195 files | pass 7 committed | test/sweep-2026-12-14 from docs/acp-beside-the-runtime: `loadConfig` copies 42 to 1 helper, `Kind: "echo"` 16 to 1 const, one deadline poll helper, session enum names, stored-wait await, narrowed SDK type (1d2f7f4..d1e01ff). All gates green, mutant caught. Open: architecture source scan needs a depguard rule (approval) |
| ralvarez-studio/planttalk-components.palette | 192 files | pass 5 committed | test/sweep-2026-12-14 from contrib/palette-custom-rows: shared scrollTo stub, codemod harness, DOM stubs without unknown casts, fixed waits to clocks (f4f7e36..e562671). Real sleeps / `waitForTimeout` 4 to 0; `as unknown as` 18 to 10 (DOM narrows kept). Full vitest 154 files / 2311 pass; 3 mutants caught. Open: the 2 e2e spec edits are unverified (no Playwright runner here); another session committed 6f7b528 on the branch mid-sweep |
| ralvarez-studio/private-repo | 183 files | pass 1 committed | test/sweep-2026-12-12: stateful harness (ef31f24), fixed waits (2354394), unknown casts (f5c6cbf). e2e not run (needs Storybook and local data); literal reuse not done |
| ralvarez-studio/private-repo | 294 files | pass 1 committed | test/sweep-2026-12-12 from build/pin-pnpm: d776dab commits the reviewed sleep-to-signal test changes (29 files, q2nh8d closed). Held: CLAUDE.md rsk blocks, spikes/sdk/probe_reload.py. Full backend run not verified (environmental failures: pidfd_open in the Py 3.12 venv) |
| ralvarez-studio/private-repo | 182 files | pass 4 committed | test/sweep-2026-12-14 from main: one prompt digest helper, evaluation fakes on events, sampler and killed-child waits, daytona overlap by events (35c3f20..5514aa7). Test `time.sleep` lines 27 to 19; elapsed-time asserts 5 to 0; 5 mutants caught. Open: 91 `# type: ignore`, 6 data-dependent skip files (owner decision) |
| ralvarez-edu/uns-platform | 179 files | pass 5, partial | test/sweep-2026-12-12 from main: KV polls, protocol lifecycle sleeps, stale fixture, SUBACK await, historian sleep (9df606c..59f0a27); health stage tick on virtual time (e4a45b5); `isolateEnv` deduped into `testdata.IsolateEnv` across 6 config packages (1730a63). 23 `*_test.go` files still call `time.Sleep` (mostly deadline-bounded polls; 8 deferred needing prod hooks); a kvbridge ctx error bug fixed in-sweep; strata e2e lane open (33x7j2) |
| ralvarez-studio/private-repo | 177 files | pending | likely a copy of the above; confirm before sweeping |
| ralvarez-studio/private-repo | 162 files | pass 5 committed | test/sweep-2026-12-14 from main (libraries clone; the projects clone is another session's): pool state wait, proc ready file, web channel, lifecycle fake-server signal, bounded docker start (792bb4f..d09502e). `time.Sleep` lines 16 to 8; full 64-package suite green; 7 of 7 mutants caught. Open: `MemoryStore.now` unexported (needs a clock option); `proc` AfterFunc cancel needs plumbing |
| ralvarez-studio/private-repo | 147 files | pass 3 committed | test/sweep-2026-12-14 from main: typed DLL browser rows via a new `dlltest` helper, faked probe deadline, elapsed-time asserts 5 to 2 (the rest are subprocess ceilings) (8976fa5..da6eb1f). Positional casts 24 to 14; both modules green; 3 mutants caught. Remaining waits are bounded polls or synctest |
| ralvarez-ts/ui-release (libraries/ralvarez-ts/ui) | 139 test files | pass 8 committed | test/sweep-2026-12-12 from main: shared matchMedia stub, typed storage and fetch stubs, shared AuthClient fake, typed column fixtures (34dfb6f..04e288c). `as unknown as` 9 to 1. Open: localStorage stub shared across two packages (needs approval); 23 test type errors in untouched lines; packages/admin typecheck fails on stale core dist |
| ralvarez-studio/private-repo | 123 files | pass 4 committed | test/sweep-2026-12-14 from feat/css-gate: no elapsed assert in observe, members built without casts (3 to 0), one draft-ready wait, no sleep before a retried call (7019698..64c3a16). `time.Sleep` lines 19 to 14; full vitest 195 pass; 3 mutants caught. 2 pre-existing `core/convert` failures (sandbox isolation); 7 sleep files left are bounded polls or perf gates |
| repuestos-edge/repuestos-edge-insiders | 105 files | pending | |
| ralvarez-studio/private-repo | 102 files | pass 5 committed | test/sweep-2026-12-14 from main: shared `testutil.FreePort/FreeAddr/WaitFor`, modbus recovery poll, no elapsed bounds on cold calls or health ticks (4ae4178..49d5f80). Elapsed asserts 7 to 0; sleep files 9 to 7 (fake-server delays, bounded polls, synctest); 37 packages / 2298 tests pass; 9 mutants caught. Open: archtest source scan needs a depguard policy; a pre-existing port TOCTOU flake in parallel opcua tests |
| ralvarez-apps/ralvapass | 101 files | pending | |
| ralvarez-ai/ralvaskills | 96 files | pending | the skill registry itself; Go |
| ralvarez-apps/ralvagym | 89 files | pending | |
| ralvarez-studio/private-repo | 84 files | pending | |
| ralvarez-studio/private-repo | 65 files | pending | |
| ralvarez-apps/ralvasend | 64 files | pending | ydfgr5: 4 Go test files call `time.Sleep` (`operatorauth_test.go`, `bootstrap/run_test.go`, `natsjs/events_subject_test.go`, `events_test.go`) |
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
- 2026-12-12: closed k9d4xm, 2rv8sn, q5ryz5, 3zfmcx, r7xq3m, p6t3qf, 7hb2wd. Commits on the three sweep branches (plc-workbench feat/backlog-sync, ralvafi test/sweep-sleeps, coding-agents feat/label-required) and ralvaskills main. Open: w1ng5e (merge or PR), v3hk8c (vtitan triage), 8zcy0a, d5lm7r, v6jkgt. Remaining repos in the table still pending.
- 2026-12-12: lesson: a test that pins one retired enum value breaks on every contract change. Name the value once and guard the mapping in a drift test. Elapsed-time budgets (performance.now) are banned; they flake under load.
- 2026-12-12: wave 1 of the autonomous sweep. Committed: planttalk (3), ralvafi (1), coding-agents (2), plc-workbench (6). Blocked on commit signing until the passphrase was entered. Open: mando (still running), coding-agents 32 router-mock files, ExploreGraph product change (needs approval), and a safety flag on a Python sleep agent started outside this session's wave (its output is not used).
- 2026-12-12 (wave 2): committed on `test/sweep-2026-12-12` in identity (6), ui (8), openplc (2), and uns-platform (5); codex-atlas scanned with no changes (verification lab sleeps are measured); mando blocked on GPG.
- 2026-12-14: reconciled backlog against repos on disk. Closed f0zdx5 (0 Go `time.Sleep` left in ralvafi) and t8pn8x (repo-tooling-architect 1.9.0+ published). Updated q2nh8d, 99g814, 4sz9nq, and w1ng5e; mando `19791da` swept up `session.test.ts` and part of `waiting.py`, leaving 27 flagged Python files and remaining `waiting.py` unstaged. Replaced missing `/tmp/plcw-tools` references in the prompt below with `RECIPES.md` section 7 and added an empty-index check before staging.
- 2026-12-14 (nearly-done branches): verified `identity` 4 `time.Sleep` files all run inside `synctest` and full suite (47 packages including `migrate`) passed at load 3.3, closing 99g814; replaced the 3 remaining TS `setTimeout` waits in `ralvafi` (`21d64263`, `1dfa1ced`; 234 web files / 1,292 pass); formatted `PlcPanel.tsx` and `ChatColumn.tsx` in `plc-workbench` (`678eefe`, `pnpm lint` clean), closing vgbz2m.
- 2026-12-14 (uns-platform): `HealthStage` tick test moved into `synctest` (`e4a45b5`); the 8 copies of `isolateEnv` collapsed into `testdata.IsolateEnv` (`1730a63`, 88 insertions / 243 deletions). Remaining sleeps in that module are deadline-bounded polls or need a production seam.
- 2026-12-14 (wave 3): plc-platform (6), openhands-plc (3), blackboard (1) and agent-runtime (7) committed on `test/sweep-2026-12-14`; palette and openevolve-plc running. `mando-lint` no longer exists on disk (its worktree was removed), so it is dropped from the table. A second session created a new pending item reusing ID `q2nh8d` (git metadata without the git CLI); one of the two files needs renaming.

## Sweep prompt (current)

Use for each repo in a new session. Keep the same rules every time.

```
Run the test-designer sweep on <repo path>, branch <branch>.
Read: skills/quality/test-designer/SKILL.md and LANGUAGES.md (ralvaskills), the repo's AGENTS.md/CLAUDE.md, and the last 15 commits (style).
Scan first: run the audit scan in skills/quality/test-designer/RECIPES.md section 7 and record before counts (test files, cases per tier, call-count asserts, own-module mocks, fixed waits, casts, duplicated setup/helper blocks).
Literals: scan test files for repeated string, number, and dict literals; for each repeated value, first check the production code for an existing constant, enum or type (grep exports) and reuse it; add a test constant only when none exists.
Casts: count `as unknown as` and real `as <Type>` casts in test files before and after; replace with builders from the generated types, typed stubs, or generics on queries. Keep a cast only with a one-line reason.
Fix in small logical changes: builders and fixtures in the repo's test helpers; enums and generated types instead of string literals; shared render/mock helpers instead of copies; no helper for one use; no new duplication. Move source-scanning tests into the linter where supported.
Design: a test must survive a contract change. Name each domain value once (a const or fixture), so a renamed or retired value touches one line. A test that pins a retired enum value gets a drift test on the mapping instead.
Time: no elapsed-time asserts and no performance.now budgets. Replace sleeps with fake timers (advance the clock) or with the signal the code emits. Triage a wait before touching it: one inside a deadline-bounded poll (a loop with a deadline and a condition) is acceptable; a blind sleep is not. A constant that hides its value (e.g. testdata.TestTimeout2s = 2s) is not a named domain value; name the value once where it means something. Run browser and timing-sensitive suites alone; check uptime first; a load average above about 10 makes their timeouts meaningless, and record the load with the result.
Absence checks (nothing mounted, nothing read) need a mutant that would mount or read, proven to fail.
Verify each change set: the repo's typecheck (tsc -b for TypeScript), lint on touched files only, touched tests. Mutation-check any test whose behaviour changed (revert with git checkout of that file, confirm clean tree). Full suite once at the end.
Commits: check signing before staging with `echo test | gpg -bsau "$(git config user.signingkey)"`. If it prompts or times out, stop and report blocked; never leave files staged when blocked (unstage by path with `git reset -q -- <paths>`), and never use --no-gpg-sign or change commit.gpgsign without the owner's explicit yes. One commit per logical set, subject 50 characters max (the commit-msg hook enforces it), imperative, no AI or Co-Authored-By trailer, body explains why, wrapped at 72.
Rules: verify `git diff --cached --name-only` is empty before staging; stage only changed files by explicit path; for a file that mixes groups, stage hunks with git apply --cached. Never git add -A, never a repo-wide git reset (use path-limited unstage). Never git stash.
Shared repos: if another session works or commits in the same repo, do not commit a repo-wide set; commit only your own paths and re-check the index before each commit.
Branches: create test/sweep-<date> from HEAD when HEAD is main or someone else's feature branch; continue an existing sweep branch. Never push, merge, rebase or checkout other branches. Never commit on another owner's branch without an explicit go-ahead.
Dirty trees: do not stage or modify any file you did not change for this sweep. If a fix needs such a file, skip it and report it.
Production code: unchanged unless a test-design fix needs a clearly scoped production change; list every such change in the report and do not make it without approval.
Never run a formatter with --write on the whole src. Never raise a timeout or add a retry to hide a flake. Stay inside the repo.
Safety flags: if a check flags your work, stop and report; do not work around it.
Report in caveman style, under 400 words: result line; before/after counts; test results with counts; files changed; commits (SHA and subject); files skipped and why; blockers.
Backlog: record the outcome in the item (an Outcome line) and in the sweep tracker; move a finished item pending -> done. An item file carries no `status` field (the folder is the lifecycle); run `python3 skills/workflows/docs-architect/scripts/docs_lint.py docs` after any move.
```
