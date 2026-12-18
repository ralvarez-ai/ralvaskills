---
title: Commit the oasdiff skill bump in the 42 repos that reference the two skills
priority: p2
section: ralvaskills
topics:
    - rsk
    - skills
---
`rsk update` ran in every project under `~/Dev/active/projects` that names `rest-api-architect` or `api-contract-reviewer`, and all 42 now resolve `rest-api-architect 1.2.4` and `api-contract-reviewer 1.2.0` in `.rsk/rsk.lock`. Nothing was committed, so those 42 working trees carry a modified `.rsk/rsk.lock`, plus `.rsk/SKILLS.md` or an `opencode/skills/...` link in the repos where the skill is pinned.

Only `private-repo` pins `rest-api-architect`, so it is the only digest that gained the oasdiff rule.

Action: commit the lock (and digest) per repo with a `chore(rsk): bump rest-api-architect to 1.2.4` message, after reviewing that no repo picked up unrelated manifest changes. Do not fold other working-tree changes into those commits.

## Progress 2026-12-17

The estate `.rsk` sweep (49 GPG-signed commits, `.rsk`-only) committed the refreshed locks and digests, oasdiff
bump included. Verified: 23 repos now resolve `rest-api-architect 1.2.4` (and `api-contract-reviewer 1.2.0` where
pinned) in `.rsk/rsk.lock`, all clean. Left: one dirty lock in the nested third-party checkout
`automation-labs-coding-agents-benchmarks/third-party/openhands-plc/.rsk/rsk.lock` — the parent repo carries ~85
dirty files from another session, so the nested repo was not touched. Close once that settles or the nested lock is
committed separately.

Status 2026-12-18: the estate `.rsk` sweep committed 114 refreshed locks GPG-signed, but this
nested checkout was not among them - `third-party/openhands-plc/.rsk/rsk.lock` is still dirty,
now showing a v1 -> v2 lock-format migration (source `@ralvarez-ai/ralvaskills` + transport)
on a detached HEAD, and the parent still carries another session's dirt. Remains open: settle
the detached HEAD or commit the nested lock separately.
