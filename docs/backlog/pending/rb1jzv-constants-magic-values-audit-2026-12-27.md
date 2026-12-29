---
title: Constants & magic values (audit 2026-12-27)
priority: p2
section: tech-debt
topics:
    - audit-2026-12-27
---
Audit 2026-12-27 — Constants & magic values.

- `internal/digest/digest.go:173` — `filepath.Join(projectDir, ".rsk", "missing-skills", name)` hardcodes `.rsk` while the same file uses `internal.ProjectFolderName` at :235; `"missing-skills"` is a one-off literal with no writer anywhere in the repo (see Skill-based #1). — Use `internal.ProjectFolderName` and export/define the `missing-skills` segment as a named constant next to it.
- `internal/mcp/tools.go:70` — jsonschema tag `jsonschema:"Defaults to 10, at most 25"` restates `defaultSearchLimit = 10` / `maxSearchLimit = 25` (tools.go:22-23) in prose; changing a constant silently desynchronizes the tool schema shown to clients. — Build the description from the constants (`fmt.Sprintf` at registration) or drop the numbers from the tag.
- `"index.json"` literal in four places: `internal/source/registry.go:26` (`IndexFileName`, canonical), `internal/mcp/cache.go:20` (`indexCacheFileName` — cache.go already imports `internal/source`), `internal/registrygen/registrygen.go:38`, `cmd/registryremove/main.go:17` (flag default `"registry/index.json"`). — Reference `source.IndexFileName` from cache.go and registrygen; keep the flag default derived from it.
- Archive size limits duplicated with identical values: `internal/git/archive.go:26-28` (`defaultMaxTotalBytes = 32 << 20`, `defaultMaxFileBytes = 8 << 20`, `defaultMaxFiles = 2000`) vs `internal/source/registry.go:33-37` (`DefaultMaxTotalBytes/MaxFileBytes/MaxFiles`, same numbers). — One shared `Limits` definition (see Duplication #2).
- `internal/registryremove/registryremove.go:29` — `gitHubRepoDefault = "ralvarez-ai/ralvaskills"` (the user's own repo) hardcoded in a library package, duplicated as `registrygen.GitHubRepoDefault`. — Move to one shared registry constant; CI helpers should take it from config, not bake it in.
- `cmd/rsk/root.go:103`, `cmd/rsk/init.go:22`, `cmd/rsk/source.go:73` — help text hardcodes `~/.config/rsk` while `config.ConfigFolderName = "rsk"` (`internal/config/fs.go:27`) and `RSK_CONFIG_HOME` can override it; help can drift from behavior. — Render the default path from `config` helpers in the Long/usage strings (low severity: docs only).
- `site/scripts/gen-data.mjs:90` — `assert(bundles.length === 15, ...)` pins the bundle count. This is an intentional drift guard per AGENTS.md (documented), not a defect — kept here only so it is not "fixed" later. — Leave as is; the guard is the point.
- `site/scripts/gen-data.mjs:89,100,109` — hardcoded counts (`15 bundles`, `13 AddCommand`, `3 mutating tools`) asserted against the tree — intentional drift gate; keep, but the numbers also live in `AGENTS.md` prose — comment cross-reference so one update reminds the other.
- `site/src/sections/Hero.tsx:24-32` and `site/src/components/Manifest.tsx:95-106` — timeline `at:`/`dur:` ms literals — choreography; acceptable, but both files hand-build the same step list shape (see duplication).
- `site/src/data/facts.ts` — hand-checked constants by documented design (header comment `:1-7`) — no action; it is the intended escape hatch.

Source: repo-audit-2026-12-27/ralvaskills.md

Update 2026-12-29: `digest.LoadInstalled` now uses `internal.ProjectFolderName` and the dead `missing-skills` path is gone; `source.IndexFileName` is the single `index.json` constant used by `internal/mcp/cache.go`, `internal/registrygen/registrygen.go` and the `cmd/registryremove` flag default. Remaining: the jsonschema limit text, the duplicated archive limits, `gitHubRepoDefault`, and the config help paths.
