# ralvaskills (`rsk`) — agent guide

The skill registry and the `rsk` CLI. `skills/` holds the published catalogue (grouped by
domain); `cmd/rsk` is the CLI that installs, pins and syncs skills into a project; `internal/mcp`
is the `rsk mcp` server; `registry/` is the generated index served at
`https://skills.ralva.dev/index.json`.

> **Publishing is load-bearing.** Pushing `main` runs the registry workflow and **auto-publishes
> every changed skill**. Do not edit `skills/**` unless the change is meant to ship, and never put
> the user's private project names or details into a bundled skill. Planning docs go in `docs/`,
> never `skills/`.

## Commands

- `task build` — build the CLI; `task cli:build`, `task cli:run -- <args>`, `task cli:lint`,
  `task cli:fmt`, `task cli:tag` (release)
- Gates: `task lint`, `task fmt`, `task lint:oneliners`, `task lint:separators`, `task lint:dashes`,
  `task lint:doccheck`, `task deadcode`, `task deps:check`
- Registry: `task registry:gen`, `registry:sync-index`, `registry:check`, `registry:clean`,
  `registry:remove[*]`, `registry:lint`, `registry:fmt`
- Tokens: `task tokens`, `task tokens:lint`, `task tokens:fmt`
- Docs: `task docs:diagrams` — render `docs/diagrams/` sources (.d2 via d2, .mmd via mmdc
  when present) to committed SVGs
- Local CI: `task ci:local` runs `.github/workflows/check-site.yml` in Docker with `act` (needs Docker
  and `NODE_AUTH_TOKEN`, or a `.secrets` file copied from `.secrets.example`); never run
  `publish-registry.yml` with it

Run `task lint` (and the registry/token checks when those areas change) before declaring done.
- `task scan:deps` — osv-scanner over every lockfile, all ecosystems (advisory; needs network).

## Landing page (`site/`)

React 19 + TypeScript + Vite, one prerendered document. `task site:dev`, `task site:build`,
`task site:check` (lint, typecheck, build, gate). Biome (`pnpm lint` in `site/`) owns formatting
and lint there. The page's numbers are generated from this repository by
`site/scripts/gen-data.mjs` before every dev run and build, and that script fails when the skills on
disk and the live registry index entries differ (the skill count is derived, not pinned), or the tree drifts from 23 bundles / 13 commands / 9 MCP tools (the count of commands is the
`AddCommand` list in `cmd/rsk/setup.go`, so `rsk source` and `rsk resolve` are not in it). `site/src/data/facts.ts` holds the
hand-checked constants and labels them on the page. It consumes `@ralvarez-ts/tokens` directly
(GitHub Packages, needs `NODE_AUTH_TOKEN`); nothing under `skills/**` or `registry/**` is read at
runtime, only at build.

## Layout

- `cmd/rsk/` — the CLI: subcommands, flags, output. Subcommands: `init`, `new`, `destroy`,
  `install`, `uninstall`, `update`, `pin`, `tools`, `catalog`, `list`, `status`, `completion`,
  `mcp`, `sync`, `source` (`add|list|remove|test|scan|trust|untrust`), `resolve`.
- `internal/` — `catalog` (indexing), `config` (machine config `~/.config/rsk/config.json`,
  bundles), `cmdx` (cobra helpers), `fsx` (atomic writes), `install` (source selection,
  constraint solving), `manifest` (`rsk.mod`/`rsk.lock`), `mcp` (project detection, tool
  registration, resources), `skill`, `source` (the factory and the registry, git, path and local
  transports), `sources` (declarations in `sources.json`, the chain, implicit sources),
  `sourceops` and `resolve` (the operations `rsk source` and `rsk resolve` share with the MCP
  tools, plain structs in and out), `trust` (`trust.json` grants), `git` (the hardened runner),
  `digest` (`.rsk/SKILLS.md`), `tool` (the Claude /
  OpenCode / Codex adapters, and `jsonAdapter` plus `jsonMCPConfig` for the eight JSON clients),
  `ui` (termkit), `update`.
- `cmd/{registrygen,registryremove,tokensreport}` — registry build helpers.
- `site/` — the landing page (React 19 + Vite): `src/sections`, `src/components`, generated
  `src/data/catalog.json`, ported styles, prerender and verify scripts. See `site/README.md`.
- `skills/<domain>/<name>/SKILL.md` — the catalogue (domains: academic, databases, design,
  encoding, frameworks, frontend, infra, languages, media, messaging, meta, protocols, quality,
  refactoring, robotics, tooling, workflows). One skill per directory; the directory name matches
  the frontmatter `name`.
- `registry/index.json` — the published index; `docs/` — design docs (e.g. `MCP_SERVER_PLAN.md`,
  `REGISTRY_FLOW.md`, `SPECS.md`); `docs/diagrams/` — D2/Mermaid diagram sources + rendered
  SVGs (`task docs:diagrams`).

## Conventions (non-obvious only)

- **Skill frontmatter:** `name` (≤64, lowercase/hyphen, must match the directory), `description`
  (≤1024; says *what* and *when*), optional `license`, `compatibility`, `metadata`,
  `allowed-tools`. Only the description loads at start; the body loads on activation, so keep it
  under ~500 lines and use `scripts/`/`references/`/`assets/` for bulk.
- **Publishing:** bump the skill's version in its frontmatter, push to `main`; CI diffs against
  `registry/index.json`, builds a tarball per new/changed skill, cuts a
  `<skill>@v<version>` release, backs it up to R2 and commits the updated index
  (`docs/guides/registry-flow.md`).
- **`.rsk/` per project:** `rsk.mod` (version, `tools` scope, skills, pinned) and `rsk.lock`
  (resolved versions + cache paths). `rsk new`/`pin` regenerate the adapter files; a second run is
  idempotent. `internal/digest` generates `.rsk/SKILLS.md` from each pinned skill's `DIGEST.md`
  (a skill without one contributes its description). The Claude adapter writes `.rsk/CLAUDE.md`
  with the single import `@SKILLS.md` (Claude Code only expands `@` imports that resolve inside
  the project, so importing the symlinked `SKILL.md` files loaded nothing), keeps `@AGENTS.md` as
  the first line of the project's `CLAUDE.md` (creating a skeleton `AGENTS.md` when the project
  has none, never editing an existing one) and appends `@.rsk/CLAUDE.md`; the OpenCode adapter
  puts `.rsk/SKILLS.md` in `opencode.json`'s `instructions` array. `AGENTS.md` stays the human-written source of truth — rsk
  only seeds it once and imports it, and `destroy`/`uninstall` leave it in place. The broader
  generated-block design (`.rsk/AGENTS.md`, skills index) is still just a proposal, see the
  rsk↔AGENTS.md design in the finance-platform repo's
  `docs/2026-10-12-ralvaskills-rsk-agents-plan.md` §7.
- **Skill sources:** `registry` (published), `local`, `official` (Anthropic). `source` resolves
  and caches under `~/.config/rsk/cache/`.
- Keep the CLI's data-on-stdout / logs-on-stderr contract and `--output json` where present.

## Agent surfaces

- **`rsk mcp`** — stdio server (launched and killed per client session; registered in
  `.mcp.json` under `mcpServers`). Read-only tools: `project_profile`, `search_skills`,
  `list_sources`, `test_source`, `scan_source`, `resolve_reference`. Mutating, each with
  `_meta["anthropic/requiresUserInteraction"] = true` and `dry_run`: `install_skills`,
  `add_source`, `remove_source`. Plus the `rsk://catalog` resource. No tool takes a trust flag, a
  confirmation or a secret: trust is `rsk source trust` at a terminal, and `add_source` registers
  untrusted. Every tool except `project_profile` has a CLI twin (a test enforces it). See
  `docs/plans/2026-10-02-mcp-server-plan.md` and the phase 1 plan.
- **`rsk` CLI** — the human-facing surface; `rsk <subcommand> --help`. Skills pinned for this repo
  itself (via `rsk`): cli-tool-architect, go-architect, logic-cleaner, repo-tooling-architect,
  skill-builder.
- **Registry** — `https://skills.ralva.dev/index.json` (GitHub Pages); consumers `rsk update`
  then `rsk install <name>`.

## Boundaries

- **Always:** bump a skill's version to publish it; keep a bundled skill generic; run `task lint`
  and the registry checks before done.
- **Ask first:** editing anything under `skills/**` (it publishes on push); regenerating
  `registry/index.json`; changing adapter config-writing (`internal/tool/*`) — it touches every
  consumer project.
- **Never:** write the user's private project names or details into `skills/**`; put planning docs
  in `skills/` (use `docs/`); commit or push unless asked; commit secrets.

## Reference

- `README.md` — what rsk is and how to install it
- `docs/plans/2026-10-02-mcp-server-plan.md` — the `rsk mcp` design
- `docs/guides/registry-flow.md` and `docs/guides/registry-setup.md` — publishing pipeline
- `docs/designs/2026-05-20-technical-specification.md` — skill/catalogue specification
- The AGENTS.md ↔ rsk design: `2026-10-12-ralvaskills-rsk-agents-plan.md` §7 (kept in the
  `finance-platform` repo's `docs/`)

## Documentación
- Structure and conventions: `docs/README.md`
- Architecture decisions: `docs/adr/` — read before structural changes; never edit the body of an accepted ADR
- Pending work: `docs/backlog/` (one file per item in `pending/`, `active/`, `done/`; the project note is `docs/backlog/project.md`); loose ideas are items too
- New docs start from `docs/templates/` and carry frontmatter
- On a relevant change: update `CHANGELOG.md` and, if warranted, add `docs/changes/`
