---
title: 'Decide the compaction moves the agents skipped as medium risk'
priority: p3
section: ralvaskills
topics:
    - skills
    - tokens
---
The compaction pass applied the low-risk cuts and skipped moves that put always-on wording in a reference file. Examples: `ui-ux-architect` §3 tokens and §11 ladder, `latex-architect` preamble list, `uru-scientific-paper-architect` typography block, `grpc-architect` §10 and `nethttp-architect` "when to pick" section, `event-driven-architect` saga block, `performance-reviewer` quick picks, `protobuf-architect` lint-catches list, `rest-api-architect` repeated status-code and payload lines. Decide per item: apply, keep, or drop. Each is an edit under `skills/**` and needs a version bump to ship.

Closed 2027-01-01 after Passes 1 and 2 + ADR 0006:

- **Done (resolved via larger passes):** `nethttp-architect` deduplicated against `gin-architect`/`rest-api-architect`; `ui-ux-architect` split out `IDE.md` and `AI_UX.md` as standalone skills (`ide-ui-designer`, `ai-ux-designer`) and slimmed `MOTION.md`.
- **No longer in this repo:** `uru-scientific-paper-architect` (moved to private source as `uru-paper-format`).
- **Keep inline (intentionally always-on; all bodies already <=12.2 KB):** `ui-ux-architect` §3/§11, `latex-architect` preamble list, `grpc-architect` §10, `event-driven-architect` saga block, `performance-reviewer` quick picks, `protobuf-architect` lint catches, and `rest-api-architect` short summary pointers. No further compaction churn needed.
