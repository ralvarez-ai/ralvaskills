---
title: Decide the popstate listener in plc-workbench route.ts
priority: p2
section: plc-workbench
topics:
    - tests
    - routing
status: done
---
`web/src/lib/route.ts` registers both a popstate and a hashchange listener. Removing popstate alone keeps every test green: a hashchange also fires on back and forward. The only case popstate covers is a pushState or replaceState that changes the hash without a hashchange, which no test exercises.

Options: keep the listener and add a test that dispatches a bare popstate after a replaceState to a new hash (recommended); or remove the listener and rely on hashchange. The removal is a production change and needs an owner decision.

Outcome (2026-12-12): kept the popstate listener and added a test that dispatches a bare popstate after a hash-only replaceState. The test fails when the listener is removed. Commit d30e839 on feat/backlog-sync.
