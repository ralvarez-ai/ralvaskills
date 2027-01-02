---
title: Consolidate duplicated dotfile/MCP installer scripts across antigravity, opencode, rtk, and zed
priority: p3
section: tech-debt
topics:
    - reuse
    - scripts
---
Cross-repo audit 2027-01-01 found duplicated scripts under `ralvarez-ai/` and `ralvarezdev/`:

- `scripts/apply-block.py`: 3 identical copies (`antigravity`, `opencode`, `zed`)
- `scripts/apply-mcp.py`: 2 drifted variants (`antigravity`, `opencode`)
- `scripts/selftest.sh`: 3 drifted variants (`antigravity`, `rtk`, `zed`)

Decide whether to centralize these in one helper repo (e.g. `ralvautils`) or keep them intentionally standalone.

## Resolution (2027-01-01)
- Reviewed side-by-side; keeping standalone per repo is the right call:
  - `apply-mcp.py`: `antigravity` writes plain JSON `mcpServers`, `opencode` edits JSONC comment-preserving `mcp.servers` — different formats, not duplicates.
  - `selftest.sh` (`267L`/`146L`/`57L`): each repo's own self-test suite.
  - `ralvautils` holds Windows PowerShell `.ps1` scripts, not Python/bash dotfiles installers.
  - `apply-block.py` (3 identical copies in `antigravity`, `opencode`, `zed`): small standalone helper so each installer repo stays self-contained.
