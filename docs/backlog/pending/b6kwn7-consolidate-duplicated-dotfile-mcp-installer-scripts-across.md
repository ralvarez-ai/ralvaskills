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
