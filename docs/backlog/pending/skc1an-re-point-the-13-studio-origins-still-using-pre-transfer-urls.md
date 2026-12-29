---
title: Re-point the 13 studio origins still using pre-transfer ralvarezdev URLs
priority: p3
section: ralvaskills
topics:
    - git
    - sweep
---

The `ralvarezdev/automation-labs-*` repos were transferred to the `ralvarez-studio` org (GitHub redirects keep the old URLs working, but the old names can be re-registered by anyone, and two were renamed in the move). Found 2026-12-27 while re-pointing `scada-kit`, whose `origin` now reads `git@github.com:ralvarez-studio/automation-labs-scada-kit.git` (verified: `ls-remote` + `fetch`, `HEAD == origin/main == cf165ca`).

Thirteen checkouts still carry the pre-transfer `origin` (all confirmed moved via `gh api`; `archived=false`):

| checkout | old origin | canonical |
|---|---|---|
| `projects/ralvarez-studio/automation-labs-apiatlas` | `ralvarezdev/automation-labs-apiatlas` | `ralvarez-studio/automation-labs-apiatlas` |
| `projects/ralvarez-studio/automation-labs-autoplc` | `ralvarezdev/automation-labs-autoplc` | `ralvarez-studio/automation-labs-autoplc` |
| `projects/ralvarez-studio/automation-labs-autoplc-harbor` | `ralvarezdev/automation-labs-autoplc-harbor` | `ralvarez-studio/automation-labs-autoplc-harbor` |
| `projects/ralvarez-studio/automation-labs-claude-design` | `ralvarezdev/automation-labs-claude-design` | `ralvarez-studio/automation-labs-claude-design` |
| `projects/ralvarez-studio/automation-labs-coding-agents-research` | `ralvarezdev/automation-labs-coding-agents` | `ralvarez-studio/automation-labs-coding-agents-research` (renamed) |
| `projects/ralvarez-studio/automation-labs-openevolve-plc` | `ralvarezdev/automation-labs-openevolve-plc` | `ralvarez-studio/automation-labs-openevolve-plc` |
| `projects/ralvarez-studio/automation-labs-openplc-plant-sim` | `ralvarezdev/automation-labs-openplc-plant-sim` | `ralvarez-studio/automation-labs-openplc-plant-sim` |
| `projects/ralvarez-studio/automation-labs-openplc-scan-gate` | `ralvarezdev/automation-labs-openplc-scan-gate` | `ralvarez-studio/automation-labs-openplc-scan-gate` |
| `projects/ralvarez-studio/automation-labs-plc-memories` | `ralvarezdev/automation-labs-plc-memories` | `ralvarez-studio/automation-labs-plc-memories` |
| `projects/ralvarez-studio/automation-labs-plc-prompts` | `ralvarezdev/automation-labs-plc-prompts` | `ralvarez-studio/automation-labs-plc-prompts` |
| `projects/ralvarez-studio/automation-labs-plcverif-viz` | `ralvarezdev/automation-labs-plcverif-viz` | `ralvarez-studio/automation-labs-plcverif-viz` |
| `projects/ralvarez-studio/automation-labs-st-corpus` | `ralvarezdev/automation-labs-st-stdlib` | `ralvarez-studio/automation-labs-st-corpus` (renamed) |
| `projects/ralvarez-studio/automation-labs-vtscada-testing` | `ralvarezdev/automation-labs-vtscada-testing` | `ralvarez-studio/automation-labs-vtscada-testing` |

Note: the two renames mean the local directory names (`automation-labs-coding-agents-research`, `automation-labs-st-corpus`) already match the new remote names; only the URL is stale. Mixed `https://` and `git@` forms in the old origins both resolve through the global `insteadOf` rewrite, so the re-point can normalise to `git@github.com:ralvarez-studio/<name>.git`.

Done when each of the thirteen has its `origin` re-pointed (or a recorded decision to keep the redirect), the tracking refs verified with a fetch, and any repo that turns out diverged or unpushed is noted here — same decision pattern as `w8nq2s`.

Update 2026-12-29: all 13 checkouts still carry the pre-transfer origin (checked with `git remote get-url origin`). Since the table was written, `automation-labs-plc-memories` and `automation-labs-st-corpus` moved to `libraries/ralvarez-studio/`; the other 11 remain under `projects/ralvarez-studio/`. Re-point each origin to its canonical `ralvarez-studio` URL and verify with fetch; the two renamed-remote rows stay as written.
