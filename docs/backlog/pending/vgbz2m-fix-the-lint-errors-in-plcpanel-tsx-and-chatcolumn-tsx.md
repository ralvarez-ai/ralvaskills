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
