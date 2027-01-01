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
- [ ] Split 4 long funcs, review 114 package vars / 2 init() (`cmd/rsk/root.go:98`, `internal/tool/tool.go:63`) / 27 map[string]any / 21 sort.Slice; add `go fix` pass to CI or task. (Partial: `cmd/rsk/root.go` `init()` removed, `newSourceCmds` & `runUpdateRegistry` split, `sort.Slice*` done, `go fix -diff ./cmd/... ./internal/...` clean; `internal/tool/*` deferred pending adapter-boundary approval.)
- [ ] Add `String()` to exported iota enum type(s): `Mode`, `Level`, `Permission`. (`project.Level`, `update.Level`, `permission.Mode` done in `dc23189`; only `tool.Permission` remains in `internal/tool/*`.)
- [x] Replace `sort.Slice*` (22 calls) with `slices.SortFunc`/`SortStableFunc`.
- [x] Review `strings.Replace` calls for `ReplaceAll`/`Cut`/`CutPrefix` equivalents. (Zero occurrences outside `internal/tool/codex.go:109`.)
- [x] Review 24 ignored `_ = call()` sites (some are intentional Close discards; verify error paths). (All non-`internal/tool/` sites are intentional `Close`/`Remove*`/`Flush`/prompt writes or `writeIndexCache` with explicit `//nolint:errcheck` comment.)
- [ ] Replace `map[string]any` (27 sites) with typed structs at boundaries where shape is known. (Zero occurrences outside `internal/tool/*`; all remaining sites are inside the adapter boundary.)
- [ ] Review 114 package-level `var`s for constants/singletons/constructor injection (remove mutable globals where possible).
- [x] Split/review functions >80 lines (4 total; top: `cmd/rsk/source.go:66` newSourceCmds (127L), `internal/mcp/signals.go:19` signalRules (113L), `cmd/rsk/update.go:227` runUpdateRegistry (91L)). (Split `newSourceCmds` into `newSourceAddCmd`/`newSourceScanCmd`/`newSourceTrustCmd` and extracted `fetchRegistryIndex` from `runUpdateRegistry`; kept `internal/mcp/signals.go` `signalRules` as a single declarative lookup table.)
- [ ] Replace `init()` setup with explicit constructors: `cmd/rsk/root.go:98`, `internal/tool/tool.go:63`. (`cmd/rsk/root.go` replaced with `newRootCmd()` + `rootPersistentPreRunE`, `//nolint:gochecknoinits` removed; `internal/tool/tool.go:63` deferred pending adapter-boundary approval.)
- [x] Pilot `encoding/json/v2`/`jsontext` on hot paths (currently 30 legacy import sites, 0 v2). (Piloted on `internal/source/registry.go` `decodeRegistryIndex` with `//go:build goexperiment.jsonv2` split + parity/bench tests against 202 KB `registry/index.json`: `V2Read` 1.81× faster and -73.2% bytes vs `V1Decoder` — 995.6 us vs 1800.4 us, 193 KB vs 719 KB.)
- [ ] Extract repeated string literals to constants/typed keys: `git`x11, `.git`x9, `rsk`x9, `Proceed?`x8, `mcp`x6. (Extracted `promptProceed = "Proceed?"` across all 8 sites in `cmd/rsk/`; `git`/`.git`/`mcp` are 1-3 occurrences per package across separate packages.)

## Progress (2026-12-31)
- go-architect docs landed: 1.28.0 `99a7e33`, pgx rules `628c78e`, hyphen rule `fb66233`; merged `origin/main` at `39fe30d` and pushed; CI registry publish triggered.
- Hyphen decision: existing hyphenated module paths grandfathered; new modules/all `cmd/*` checked (`--modules` opt-in).
- Replaced all 21 `sort.Slice*` calls and 2 `sort.Strings` calls with `slices.SortFunc`/`slices.SortStableFunc`/`slices.Sort` + `cmp.Compare`/`cmp.Or` across `internal/{source,tokensreport,digest,catalog}` and `cmd/rsk/{list,rename}.go`.
- Added `String()` methods to `project.Level`, `update.Level`, and `permission.Mode` (left `internal/tool/*` untouched per `AGENTS.md` adapter boundary).
- Extracted `promptProceed = "Proceed?"` in `cmd/rsk/helpers.go` (8 sites across `source.go`, `sync.go`, `install.go`, `uninstall.go`, `destroy.go`, `update.go`). (`74500c0`)
- Split `newSourceCmds` (`cmd/rsk/source.go`) into `newSourceAddCmd`, `newSourceScanCmd`, `newSourceTrustCmd`; extracted `fetchRegistryIndex` from `runUpdateRegistry` (`cmd/rsk/update.go`). (`74500c0`)
- Replaced `cmd/rsk/root.go` `init()` with `newRootCmd()` + `rootPersistentPreRunE` (passing `root` into `setupCommands`, `registerSourceCommands`, `registerResolveCommand`) and dropped `//nolint:gochecknoinits`. (`74500c0`)
- Added `encoding/json/v2` pilot for `decodeRegistryIndex` (`internal/source/registry_json_{v1,v2}.go`, parity + bench tests against `registry/index.json`). (`74500c0`)
  - `V1Decoder`: 1,800,383 ns/op, 718,787 B/op, 2,433 allocs/op
  - `V1ReadAllUnmarshal`: 1,285,174 ns/op, 659,674 B/op, 2,433 allocs/op
  - `V2Unmarshal`: 790,790 ns/op, 192,912 B/op, 2,408 allocs/op
  - `V2Read`: 995,576 ns/op, 192,973 B/op, 2,409 allocs/op
- Verified: `env -u RSK_DIGEST_BUDGET go test -count=1 -race ./cmd/rsk/... ./internal/source/...`, `GOEXPERIMENT=jsonv2 go test -count=1 -race -run TestDecodeRegistryIndexJSONv2Parity ./internal/source/...`, `golangci-lint run --config .golangci.yml ./cmd/rsk/... ./internal/source/...`, `go vet`, `go fix -diff ./cmd/... ./internal/...` (clean), `lint:oneliners`, `lint:names`, `lint:separators`. Pre-existing `digest.TestMeasure` (6362 > 4000 budget after 1.29.0 digest) and shell `RSK_DIGEST_BUDGET=10000` remain unchanged.
- Remaining (deferred): `internal/tool/*` (`tool.Permission.String()`, `tool.go:63` `init()`, `codex.go:109` `strings.Replace`, `map[string]any` sites — requires approval per `AGENTS.md`), review 114 package-level `var`s.