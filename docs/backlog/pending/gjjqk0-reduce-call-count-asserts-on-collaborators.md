---
title: Reduce call-count asserts on collaborators
priority: p2
section: ralvafi
topics:
    - mocks
    - go
---
About 190 assert lines check calls on fakes or mocks rather than results. The fakes are hand-written, which is the right shape, so only the call asserts are the problem.

Action: Start with the 20 files that have the most call asserts. Replace each with an assertion on the fake's state or the returned value.

Acceptance: Call-count asserts on collaborators fall by half, and the suite stays green.

Status (2026-12-14): triage of the 20 top files. Done: `PayNowDialog.test.tsx` (6 sync waits now wait on the recorded-payment toast; `0abf00bb`) and `useOutboxSync.test.tsx` (one redundant count; `ed77f3a`). Triaged as keep: the backoff and retry-timer asserts in `useOutboxSync` (the schedule is the behaviour), the online/offline routing pairs in `useMovementWrites` (api vs enqueue is the hook's whole contract), and `not.toHaveBeenCalled` guards that prove "refused without calling the API". Remaining TS `toHaveBeenCalled*` lines: 276.

