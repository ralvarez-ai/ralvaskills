---
title: Finish pushing local-only and pre-dirty repos from rbg rollout
priority: p3
section: ralvaskills
topics:
    - ops
    - repo-tooling
related:
    - ralvabacklog#jxz51q
---
Follow up on the remaining local-only commits and pre-dirty working-tree files updated during the `rbg` (`0.2.0`), `docs-architect` (`1.3.2`), `go-architect` (`1.24.2`), and private `@ralvarezdev/skills/ralvabacklog` (`0.1.0`) rollout:

- **Local-only commits not pushed (`no-upstream` or diverged):**
  - `libraries/ralvarez-studio/automation-labs-busbar-plcruntime`
  - `projects/ralvarez-apps/product-photo-editor`
  - `projects/ralvarez-studio/automation-labs-apiatlas`
  - `projects/ralvarez-studio/automation-labs-codex-atlas`
  - `projects/ralvarez-studio/automation-labs-openhands-plc`
  - `projects/ralvarez-studio/automation-labs-plcopenxml`
  - `projects/ralvarez-studio/automation-labs-plcopenxml-py`
  - `projects/ralvarez-studio/automation-labs-busbar` (`behind=17, ahead=10` on `origin/main`)
- **Pre-existing dirty `.rsk/` repos (29 total across `rsk update` / `ralvabacklog` install):** `.rsk/` was updated on disk without committing so pre-existing unrelated `notebook-source-writer` / `rsk.lock` diffs stayed isolated.
- **Other pre-dirty / pre-staged working trees:**
  - `projects/ralvarez-studio/automation-labs-agents4plc-harbor`: `mise.toml` updated on disk to pin `rbg` `0.2.0` alongside pre-existing `ralvaskills`/`act` changes.
  - `projects/ralvarez-studio/automation-labs-explainers`: updated on disk but skipped committing due to pre-staged `docs/backlog/pending/vv5xnn-*`.
  - Pre-existing untracked `.mcp.json` updated on disk in `libraries/ralvarez-go/finance` and `projects/ralvarez-studio/automation-labs-plcruntime` (`opencode.json` committed/pushed).
- **Completed (2026-12-17):**
  - Applied `~/.config/mise/config.toml` via `chezmoi` (`go:go.ralva.dev/ralvabacklog/cmd/rbg = "v0.2.0"` live on PATH; unrelated dotfiles left unapplied).
  - Registered `"rbg"` (`rbg mcp --read-only`) across all 31 private item-backlog repos missing it (29 pushed, `product-photo-editor` & `codex-atlas` local-only), plus pinned `rbg` `0.2.0` in `projects/teamsteelbot/klevor/mise.toml`.
  - Wired `projects/ralvarez-studio/automation-labs-mando` locally with gitignored `mise.local.toml`, `.mcp.json`, `.rsk/`, and `.agents/`.
- **2 private item-backlog repos without `.rsk/rsk.mod`:** `projects/ralvarez-apps/product-photo-editor` and `projects/teamsteelbot/klevor` (decide whether to wire `rsk` + `@ralvarezdev/skills/ralvabacklog`).
- **Private item-backlog repos without `mise.toml`:** `libraries/ralvarez-ts/charts`, `libraries/ralvarez-ts/tokens`, `projects/ralvarezdev/skills`, and `projects/ralvarez-apps/product-photo-editor` (decide whether `charts`/`tokens`/`product-photo-editor` need `mise.toml` or rely on the global `chezmoi` pin).

Done when each local-only or pre-dirty repository is reconciled and pushed, remaining `.rsk` / `mise.toml` decisions for `product-photo-editor`, `klevor`, `charts`, and `tokens` are settled, and `rbg check --root docs/backlog` stays green.

_Moved from the `ralvabacklog` backlog on 2026-12-29: estate rollout tracking lives here._

Update 2026-12-29 (check): several listed paths have since moved to `libraries/ralvarez-studio/` (`plcopenxml`, `plcopenxml-py`, `plcopenxml-ts`, `explainers`, `iec-st-lsp`, `busbar`, `plcruntime` (was `busbar-plcruntime`), and `scada-kit`). `automation-labs-busbar` and `ralvarez-ts/ui` are no longer diverged: each is `ahead 1` at the 2026-12-29 tooling commit (`309ee7c` for busbar). `product-photo-editor`, `ralvacar` and `automation-labs-plc-skills` have no remote; the plcopenxml family, `iec-st-lsp`, `openhands-plc` and `codex-atlas` have remotes but no upstream tracking set. The 2026-12-29 sweep committed `chore(tooling): upgrade rbg/rsk pins and skills` in about 96 repos and none was pushed; see the new push item (`ralvaskills#ygsqms`). `projects/teamsteelbot/klevor` is no longer present under `active/`.
