---
title: Skill-based improvements (audit 2026-12-27)
priority: p2
section: tech-debt
topics:
    - audit-2026-12-27
---
Audit 2026-12-27 — Skill-based improvements.

- Dead/legacy fallback path: `internal/digest/digest.go:172-181` `LoadInstalled` falls back to `.rsk/missing-skills/<name>` — no code in the repo ever writes that directory (grep across `cmd/`, `internal/`, `site/scripts`, `scripts` finds only this reader). Likely an rsk 2.x leftover. — Verify against history, then delete the fallback and the literal, or document the writer.
- `internal/update/check.go:206-213` — the duplication comment is honest but the two implementations have already diverged (dedupe vs no dedupe; swallowed errors vs propagated). Per design-patterns/code-design-refactor: shared seam, not parallel copies. — Same fix as Duplication #1; until then the comment understates the risk (behavioral, not just cosmetic).
- `internal/mcp/tools.go:22-24,70` — schema prose vs constants (Constants #2) is exactly the "hand-written schema drifts from the API it wraps" problem the repo's own mcp-architect skill warns about. — Generate the description text from the constants.
- `internal/sourceops` + `internal/mcp` split is healthy (CLI twins enforced by a test per AGENTS.md); `internal/mcp/batch.go` is a clean alias layer over `mcpserver`. No action — noted so future refactors do not "simplify" it into duplication.
- cli-tool-architect: data-on-stdout/stderr-logs contract and `--output json` are consistently honored (`cmd/rsk/output.go` printer, `cmd/rsk/budget.go` warning goes to stderr). No gaps found.
- go-architect: package layout matches the conventions (client adapters in `internal/tool`, shared ops in `internal/sourceops`, transports in `internal/source`); the one naming smell is `internal/sources` (plural, declarations) vs `internal/source` (singular, resolvers) — confusing at a glance but consistent and documented; renaming is churn. — Leave; add a package doc cross-reference if anything.
- typescript-architect: fix the `as unknown as` (above); `verbatimModuleSyntax`/`satisfies` already respected elsewhere.
- react-architect: `SectionHeader` extraction removes the last repeated JSX shell; `useFilm`/`useMotion` hooks are well-shaped — keep.
- logic-cleaner: Hero.tsx:10-11 identical consts — merge.
- design-patterns: no pattern debt; the film engine + generated-data split is clean.

Source: repo-audit-2026-12-27/ralvaskills.md
