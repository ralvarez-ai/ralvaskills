---
title: Replace model casts and duplicate helpers in plc web tests
priority: p2
section: plc-workbench
topics:
    - test-data
    - typescript
status: done
---
39 `as unknown as` casts in web tests, and helpers copied across files: `setup` (8), `change` (7), `chat` (6), `renderPanel` (4), `stream` (4).

Action: Add typed builders where a generated model exists (src/api/types.ts). Move the shared render helpers into src/test. Keep per-file shapes local.

Acceptance: No `as unknown as` left in web tests except DOM types. Lint, `tsc -b` and the web suite pass.

Outcome (2026-12-12): model casts and duplicate helpers in plc-workbench web tests removed in 158b4d5 (cast pass) and the earlier dedupe commits. Tests: 218 files pass, typecheck clean, 1941 tests.
