---
title: Review the work of the flagged Python sleep agent
priority: p1
section: test-sweep
topics:
    - security
    - python
---
A subagent named "Python sleep triage and fix" was flagged by the safety check during the wave 1 sweep. It was not started by the wave 1 plan, and its output is not used. Its work has not been reviewed.

Action: identify which session started it, list the repos and files it changed, and review each change before any commit. Do not merge or push anything from it until reviewed.

Status (2026-12-14): in `private-repo` (`test/sweep-2026-12-12`, HEAD `19791da`), 27 Python test/fake files from that session sit unstaged on disk alongside unstaged edits in `backend/tests/waiting.py` (commit `19791da` already swept up `frontend/src/state/session.test.ts` and part of `waiting.py`). Still unreviewed and held before any commit.

Outcome (2026-12-14): reviewed file by file (keep 29, rework 2). The 29 test-only changes (polls to `wait_until`, sleeps to events or ordering, two elapsed-time asserts dropped, no red flags) are committed as `d776dab` on `test/sweep-2026-12-12`. Held back: `CLAUDE.md` (rsk-generated import and MCP pointer blocks) and `spikes/sdk/probe_reload.py` (a `pgrep`-to-`/proc` refactor outside the sleep scope). Untracked `.agents/mcp_config.json` and rsk skill symlinks under `frontend/.claude` and `site/.claude` left alone.

