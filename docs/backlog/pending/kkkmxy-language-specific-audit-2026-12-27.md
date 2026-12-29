---
title: Language-specific (audit 2026-12-27)
priority: p2
section: tech-debt
topics:
    - audit-2026-12-27
---
Audit 2026-12-27 — Language-specific.

- Go — repeated panic-on-wiring boilerplate: `cmd/rsk/flags.go:54,70`, `internal/cmdx/flags.go:15,25`, `internal/cmdx/include.go:49,60`, `internal/config/bundles.go:79`, `internal/tool/tool.go:108` all do `panic(fmt.Sprintf("... %q ...: %v", name, cmd.Name(), err))` for init-time registration failures. — One `cmdx.Must(err)`/`mustRegister` helper; the message format stays, the repetition goes.
- Go — `internal/digest/digest.go:174` hardcodes the tool-folder search list `{ClaudeFolderName, OpenCodeProjectFolderName, AgentsFolderName}`; the `internal/tool` registry already knows every adapter's `ProjectSkillsDir` (claude, opencode, codex/agents, gemini, kimi, droid, antigravity, cursor). `LoadInstalled` therefore cannot find skills installed through the other adapters, and digest previews under-report. — Iterate registered tools (`tool.List()` + `ProjectSkillsDir`) instead of a literal list; fixes drift when an adapter is added.
- Go — `internal/source/registry.go:40-52` `tarLimits`/`defaultTarLimits` mirrors `internal/git/archive.go` `Limits`/`withDefaults` (zero-field-takes-default pattern implemented twice). — One type (see Duplication #2).
- TS — inline `style={{...}}` object literals recreated per render in sections (`Catalogue.tsx:175,185`, `Hero.tsx:202,215`, `Footer.tsx:20`, `ClientFanOut.tsx:78`); mostly one-off values, but the `--i`/`--stagger` CSS-variable casts (`Hero.tsx:202`, `Catalogue.tsx:426`) repeat. — Hoist static style objects to module constants; a `cssVar(name, value)` helper for the typed CSS-variable casts.
- TS — `site/src/lib/useFilm.ts:14` `Step._p` exposes an underscore-prefixed internal field in a public interface. — Keep `Step` read-only and track last-progress in a closure/WeakMap inside the engine.
- Py — `site/scripts/compare-diff.py` and `site/scripts/compare-states.py` are dense single-line scripts (`out=sys.argv[1]; thr=int(sys.argv[2])`, multiple statements per line, 100+ char lines, no functions). Acceptable for throwaway comparison tools, but they are the only Python in `site/scripts` and both re-implement "load mock/web JSON, diff pixels at threshold". — One `site/scripts/lib/diff.py` with `load_capture()`, `pixel_diff(a, b, thr)`; scripts become thin mains.
- Py — `scripts/rewrite_mcp_recipes_section12.py` is a one-shot migration (giant `SECTION` string, already applied to a bundled skill). — Candidate for deletion once confirmed applied; keeping it invites re-running it.

Source: repo-audit-2026-12-27/ralvaskills.md

Update 2026-12-29: the error-based panic-on-wiring sites now call `cmdx.Must(err, context)` from `internal/cmdx/must.go` (`cmd/rsk/flags.go`, `internal/cmdx/flags.go`, `internal/cmdx/include.go`, `internal/config/bundles.go`); `internal/tool/tool.go` still panics on a duplicate ID, which has no error and is deliberately unchanged. `scripts/rewrite_mcp_recipes_section12.py` is deleted. Remaining: the digest folder list, the tar-limits merge, the TS bullets and the Python diff helper.
