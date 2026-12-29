---
title: Missing models/types (audit 2026-12-27)
priority: p2
section: tech-debt
topics:
    - audit-2026-12-27
---
Audit 2026-12-27 — Missing models/types.

- `internal/tool/json.go:29,173-200`, `internal/tool/codex.go:62,76` — the eight JSON client configs are handled as raw `map[string]any` end to end (read, mutate, write); server entries are built as untyped maps (`claude_mcp.go:23`, `opencode_mcp.go:19-36`, `cursor.go:32`). Heterogeneous client files justify maps, but the rsk-owned entries are a known shape. — Typed struct per rsk-registered server entry (command/args/type/url), marshaled into the map at the boundary; keeps `jsonMCPProvider` and removes string-key typos.
- `internal/mcp/sources_tools.go:251` — `resolveHandler(deps Deps) sdk.ToolHandlerFor[ResolveReferenceIn, any]`: the `any` output hides whether the single form returns `resolve.Result` and the batch form `BatchResult[resolve.Result]`. — Type the second parameter (or split single/batch handlers) so the SDK schema matches the payload.
- Name→value maps as primitive obsessions: `cmd/rsk/init.go:170` (`map[string]string` global targets), `cmd/rsk/rename.go:157` (`localAliases`), `cmd/rsk/update.go:335` (`projectLockedVersions`), `internal/update/check.go` `LockedVersions`, `cmd/rsk/list.go:191` (`dirToTool`). Each is really a list of (name, path/version) pairs with ordering and lookup needs. — Small named types or `[]struct{Name, Value}` where order/duplicates matter; keep maps only for pure lookups.
- `site/src/data/types.ts:45` — `export const data = catalog as unknown as Catalog` double-casts generated JSON, bypassing all type checking on the one object every section reads. The generator validates at build time, but nothing validates at runtime or in the editor beyond the cast. — A tiny `parseCatalog(unknown): Catalog` (or `satisfies` in the generator's output check) so a malformed catalog.json fails loudly instead of at first render.
- `site/src/data/types.ts:43` — `catalog as unknown as Catalog` double assertion on generated JSON — typescript-architect violation (`as` only after validated parse): zod-parse `catalog.json` in `gen-data.mjs` output or at import, then `satisfies`.
- `site/src/data/facts.ts:24-26` — `ProfileSignal.kind: string` — union of the kinds the generator emits; drives conditional rendering downstream.

Source: repo-audit-2026-12-27/ralvaskills.md

Update 2026-12-29: `ProfileSignal.kind` is now the `ProfileSignalKind` union in `site/src/data/facts.ts`, with `Signals.tsx` keeping a `Set<string>` for the lookup. Remaining: the typed JSON-client entries, the `resolveHandler` output type, the name→value maps and the two `catalog as unknown as Catalog` casts.
