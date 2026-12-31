# Documentation

Index and conventions for this folder. One doc type per folder; the folder and the
frontmatter `status` tell you the state.

| Folder | Holds |
|---|---|
| adr/ | Architecture decisions, numbered, immutable once accepted |
| backlog/ | project.md, one file per item in pending/, active/ and done/ |
| ideas/ plans/ designs/ | The path from thought to build |
| reviews/ changes/ | Dated records; never rewritten |
| guides/ methodology/ | Living procedures and working rules |
| diagrams/ | Diagram sources (.d2, .mmd) + rendered SVGs (`task docs:diagrams`) |
| templates/ archive/ | Doc templates; finished or obsolete docs |

Rules: frontmatter on every doc; relative links; drafts older than 2 months are promoted
or deleted; moving a file changes its state.
Diagrams: three surfaces, one diagram per surface. A diagram that belongs to a doc page is
an inline fenced Mermaid block (GitHub renders fences in place); a diagram browsed on its
own is a `.mmd` in `diagrams/` (GitHub renders `.mmd` file views natively); a complex
layout is a `.d2` source rendered to `.svg` by `task docs:diagrams` (needs `d2` on PATH;
`.mmd` exports via `mmdc` only when installed, GitHub does not need it). Commit source and
rendered `.svg` together; edit the source, never the SVG; never gitignore the `.svg`.
Group into domain subfolders once diagrams grow; the task renders any depth.
Routine: capture daily, triage weekly, prune monthly.
Check: `python3 <skill>/scripts/docs_lint.py docs`

The path from thought to archive:

```mermaid
flowchart LR
  inbox[backlog inbox] --> ideas[ideas]
  ideas --> plans[plans]
  plans --> designs[designs]
  designs --> adr[adr]
  adr --> backlog[backlog item]
  backlog --> done["done/ + status: done"]
  done --> archive[archive]
```

## Index

## adr/

| No. | Doc | Status |
|---|---|---|
| 0001 | [Skill names keep `-architect` as the conventions marker](adr/0001-keep-the-architect-skill-suffix.md) | superseded by 0002 |
| 0002 | [Rename ten skills, and make a rename resolvable](adr/0002-rename-ten-skills-with-registry-aliases.md) | accepted |
| 0003 | [One source chain, one reference grammar, and no credential in rsk](adr/0003-source-chain-and-reference-grammar.md) | accepted |

## designs/

| Date | Doc | Status |
|---|---|---|
| 2026-05-20 | [ralvaskills — Technical Specification](designs/2026-05-20-technical-specification.md) | active |
| 2026-11-04 | [Landing page — round 1 and combined page](designs/2026-11-04-ralvaskills-landing-page.md) | draft |
| 2026-11-11 | [Skill rename aliases and manifest migration](designs/2026-11-11-skill-rename-aliases.md) | active |
| 2026-11-21 | [Private and remote skill sources](designs/2026-11-21-private-and-remote-skill-sources.md) | draft |
| 2026-12-31 | [External skill sources, qualified bundles, and mobile signals](designs/2026-12-31-external-skill-sources-and-bundles.md) | draft |

## guides/

| Date | Doc | Status |
|---|---|---|
| 2026-05-22 | [Registry Flow](guides/registry-flow.md) | active |
| 2026-05-22 | [Registry Setup](guides/registry-setup.md) | active |

## plans/

| Date | Doc | Status |
|---|---|---|
| 2026-10-02 | [MCP Server Plan — `rsk mcp`](plans/2026-10-02-mcp-server-plan.md) | active |
| 2026-11-04 | [Landing page — work brief](plans/2026-11-04-landing-page-brief.md) | draft |
| 2026-11-12 | [MCP registration for Claude Code, Codex, and OpenCode](plans/2026-11-12-mcp-client-support.md) | draft |
| 2026-11-17 | [Permisos por skill — declarar, aplicar al instalar y reconciliar al actualizar](plans/2026-11-17-per-skill-permissions.md) | draft |
| 2026-11-20 | [Adopt selected pstack skills, with attribution](plans/2026-11-20-adopt-pstack-skills.md) | done |
| 2026-11-21 | [Phase 1: git and path sources, `rsk source`, and the trust rules](plans/2026-11-21-source-chain-phase-1.md) | active |
| 2026-11-22 | [Roll-out of `rsk` 3.10.0 to the consumers](plans/2026-11-22-consumer-rollout-rsk-3-10.md) | draft |

## reviews/

| Date | Doc | Status |
|---|---|---|
| 2026-11-06 | [Skill digests and compaction](reviews/2026-11-06-skill-digests-and-compaction.md) | active |
| 2026-11-11 | [Skill naming review — all 67 names](reviews/2026-11-11-skill-naming-review.md) | active |
| 2026-12-22 | [Review: brand-identity-designer and social-post-designer](reviews/2026-12-22-brand-identity-and-social-post-skills.md) | done |

