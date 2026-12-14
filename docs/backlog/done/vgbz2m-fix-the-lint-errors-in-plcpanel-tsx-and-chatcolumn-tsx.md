---
title: Fix the lint errors in PlcPanel.tsx and ChatColumn.tsx
priority: p2
section: plc-workbench
topics:
    - lint
---
`pnpm lint` fails on import order and formatting in src/plc/PlcPanel.tsx and src/shell/ChatColumn.tsx. These files are not tests, but they block the lint gate.

Action: Run the project's formatter and import organiser on those two files only.

Acceptance: `pnpm lint` exits 0.

Outcome (2026-12-14): formatted `web/src/plc/PlcPanel.tsx` and `web/src/shell/ChatColumn.tsx` with Biome (`678eefe` on `feat/backlog-sync`); `pnpm lint` (797 files, 0 errors), `pnpm typecheck`, and `PlcPanel.test.tsx` (10 passed) all pass.
