---
title: Make the PlcPanel closed-view check fail on a read
priority: p2
section: plc-workbench
topics:
    - tests
status: done
---
`web/src/plc/PlcPanel.test.tsx` "reads nothing until it is opened" asserts the closed panel has no element matching `[id$="-content-plc"]`. No mutant tried makes it fail. The accordion's `AccordionContent` (from `@planttalk-components`, aliased to web/node_modules/planttalk-components/src/index.ts) returns null while closed, so the `open &&` guard is redundant.

Fix: assert the read itself after a flush, or assert the runtime section's own DOM, using a seam that a regression would actually hit. Verify with a mutant that really mounts the section while closed.

Outcome (2026-12-12): the closed-view check now asserts the query cache is empty after render. It fails on a mutant that mounts the runtime section outside the accordion, and passes on the real code. Commit 4eabc24 on feat/backlog-sync.
