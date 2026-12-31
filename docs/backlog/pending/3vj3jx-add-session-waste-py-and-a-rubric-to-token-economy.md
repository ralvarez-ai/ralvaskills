---
title: Add session-waste.py and a rubric to token-economy
priority: p2
section: ralvaskills
topics:
    - skills
    - tokens
---
Personal side of the session-waste split agreed on 2026-12-29 (the runtime side is `agent-runtime#3r11dn`). Add `session-waste.py` beside `skills/meta/token-economy/scripts/session-usage.py`, reading `~/.claude/projects/*/*.jsonl`. Count failed tool calls, identical repeated calls, re-reads of the same file, permission denials, and probe-then-act loops. A rubric file in the same skill defines each signal and its threshold; both this script and the runtime's Go implementation share that definition, so keep example sessions as test cases to catch drift. Findings become ralvaskills backlog items for a person to review.

About one hour, no model calls. Editing under `skills/**` publishes on push: ask the owner first. Done when the script runs on real transcripts, the rubric defines every signal and threshold, and fixture sessions test the signals.
