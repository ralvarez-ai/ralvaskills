---
title: Address Go review 2026-12-31 findings
priority: p2
section: tech-debt
topics:
    - go-review-2026-12-31
---
## Context
Portfolio Go review 2026-12-31: 39928 non-generated Go LOC across 1 module(s). Use go.ralva.dev/* personal libraries. Keep go-architect conventions; keep this task scoped.

## Findings
- [x] go-architect 1.28.0 docs update is in working tree (uncommitted): `SKILL.md`, `STACK.md`, `DIGEST.md`, `LAYOUTS.md`, `CHANGELOG.md` updated with koanf v2, Go 1.26/1.27 syntax, go.work/vendoring rules; review, commit skill/docs, regenerate registry index and publish when approved. (Docs committed in `99a7e33` and follow-up `628c78e`, version now 1.29.0; the index is CI-owned, do not pre-sync it: publish happens on push - CI diffs skills against `registry/index.json`, cuts `go-architect@v1.29.0` and commits the index update.)
- [x] Reconcile `check-no-dash-names.sh` with ecosystem reality: 104/234 active modules contain hyphens (`github.com/planttalk/plc-platform`, `go.ralva.dev/uns-contracts`); decide grandfather/scope wording vs renames. (Decided 2026-12-31: existing hyphenated module paths grandfathered, no mass rename; the ban binds new module paths and all `cmd/<name>` dirs. Rule text in `SKILL.md` §17 and DIGEST updated; script checks `cmd/*` by default, `--modules` audits module paths.)
- [ ] Split 4 long funcs, review 114 package vars / 2 init() (`cmd/rsk/root.go:98`, `internal/tool/tool.go:63`) / 27 map[string]any / 21 sort.Slice; add `go fix` pass to CI or task.
- [ ] Add `String()` to exported iota enum type(s): `Mode`, `Level`, `Permission`.
- [x] Replace `sort.Slice*` (22 calls) with `slices.SortFunc`/`SortStableFunc`.
- [ ] Review `strings.Replace` calls for `ReplaceAll`/`Cut`/`CutPrefix` equivalents.
- [ ] Review 24 ignored `_ = call()` sites (some are intentional Close discards; verify error paths).
- [ ] Replace `map[string]any` (27 sites) with typed structs at boundaries where shape is known.
- [ ] Review 114 package-level `var`s for constants/singletons/constructor injection (remove mutable globals where possible).
- [ ] Split/review functions >80 lines (4 total; top: `cmd/rsk/source.go:66` newSourceCmds (127L), `internal/mcp/signals.go:19` signalRules (113L), `cmd/rsk/update.go:227` runUpdateRegistry (91L)).
- [ ] Replace `init()` setup with explicit constructors: `cmd/rsk/root.go:98`, `internal/tool/tool.go:63`.
- [ ] Pilot `encoding/json/v2`/`jsontext` on hot paths (currently 30 legacy import sites, 0 v2).
- [ ] Extract repeated string literals to constants/typed keys: `git`x11, `.git`x9, `rsk`x9, `Proceed?`x8, `mcp`x6.

## Progress (2026-12-31)
- go-architect docs landed: 1.28.0 `99a7e33`, pgx rules `628c78e`, hyphen rule `fb66233`; merged `origin/main` at `39fe30d` and pushed; CI registry publish triggered.
- Hyphen decision: existing hyphenated module paths grandfathered; new modules/all `cmd/*` checked (`--modules` opt-in).
- Replaced all 21 `sort.Slice*` calls and 2 `sort.Strings` calls with `slices.SortFunc`/`slices.SortStableFunc`/`slices.Sort` + `cmp.Compare`/`cmp.Or` across `internal/{source,tokensreport,digest,catalog}` and `cmd/rsk/{list,rename}.go`.
- Added `String()` methods to `project.Level`, `update.Level`, and `permission.Mode` (left `internal/tool/*` untouched per `AGENTS.md` adapter boundary).
- Verified: `go vet ./...`, `gofmt`, `env -u RSK_DIGEST_BUDGET go test -count=1 ./cmd/rsk/...` (ok) and affected `internal/*` packages. Note pre-existing `digest.TestMeasure` fails (6362 > 4000 budget after 1.29.0 digest) and `RSK_DIGEST_BUDGET=10000` in shell env breaks `budget_test.go`.
- Remaining (deferred): `internal/tool/*` (`tool.Permission.String()`, `tool.go:63` `init()`), `cmd/rsk/root.go:98` `init()`, long funcs, `map[string]any`, JSON v2 pilot, repeated literals.