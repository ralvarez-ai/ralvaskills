---
title: Decide where the layout tests run
priority: p2
section: plc-workbench
topics:
    - ci
    - layout
---
`task web:test:layout` runs the three browser layout files (40 cases, real Chromium). Nothing runs it: CI is manual dispatch and has no step for it. It is also flaky under the old fixed waits, which are now settled.

Action: Choose a schedule (nightly or on demand with a named owner) or delete the lane. Record the choice in the Taskfile description.

Acceptance: A named job or schedule runs the lane, or the task and files are removed.
