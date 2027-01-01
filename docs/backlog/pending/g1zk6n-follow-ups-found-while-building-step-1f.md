---
title: 'Follow-ups found while building step 1f'
priority: p2
section: ralvaskills
topics:
    - rsk
    - sources
related:
    - ralvaskills#3k7vqe
---
Found while building and running step 1f; none blocks the first release.

- ~~A versionless skill digests as "no digest, and not readable here".~~ Fixed 2026-11-22: `digest.Load` reads the frontmatter leniently, so the description is kept.
- **The MCP `install_skills` pin shows no digest text.** The CLI shows it and asks (trust rule 7); the tool writes `.rsk/SKILLS.md` for a non-default source after the client's approval of the input only. Decide whether the tool returns the text and refuses to pin until the user confirms it.
- **`rsk update` rewrites `.rsk/SKILLS.md` when a pinned remote skill's digest changes, with no confirmation** (trust rule 7 is only enforced at pin time). Decide whether update should show the new text, and whether the MCP `install_skills` pin must (1h).
- ~~**`rsk status` labels a `--from` skill as `reg`.**~~ Fixed 2026-12-31: `skill.DetectSource` returns `SourcePath` for unknown paths when `repoPath == ""` (registry mode) instead of falling back to `SourceRegistry`.
- ~~**`rsk status --global` orders its tool sections differently between runs**~~ Fixed 2026-12-31: `status.BuildSections` sorts `cfg.GlobalTargets` keys (`slices.Sorted(maps.Keys(...))`).
- ~~**`deadcode` reports `git.Clone` as unreachable**~~ Already removed (`internal/git/git.go` now only has `Pull` and `Behind`).
- **The landing page counts commands from `setup.go`'s `AddCommand` list,** which leaves out `rsk source` and `rsk resolve`.
- ~~`AGENTS.md` still calls the `rsk mcp` tools "planned" and lists three.~~ Fixed 2026-11-22 (`2a2e35d`).
- **The `rsk-guide` skill does not know `resolve`, `--from`, `--trust`, `--save`, `source scan` and the six source tools yet.** Approved by the owner 2026-11-22; blocked by the permission classifier, tracked as `7bxgw3`.
- **An implicit source cannot carry `roots`, `excludes` or a `rev`.** A repository that needs them (`cursor/plugins` has `pr-review-canvas` twice) is registered with `rsk source add --roots`. `rsk source scan` (1h) should show the clash before a user hits it.
- **An implicit source cannot be private,** so `rsk install @owner/repo/name` for a private repository pins into the committed files. Decide whether the implicit prompt should offer to register it private, or `--private` should be a flag of `install`.
- **Codex was not run for 1g.** rsk writes no digest for it, so nothing can leak, but whether a future Codex import exists is worth re-checking; the exclude file's Windows paths are untested.

