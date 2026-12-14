---
title: Drop or archive the openevolve-plc-resume duplicate
priority: p3
section: test-sweep
topics:
    - repos
    - dedupe
---
The 2026-12-14 audit found `private-repo` carries the same docs and backlog IDs as `openevolve-plc` (`d21722` in both), with `project: openevolve` in 7 files and 133 non-exact mentions. It is a copy of the original, not an independent project, so sweeping it separately would duplicate the same findings.

Action: decide whether to archive it on GitHub or keep it as a read-only copy, and record the decision so the sweep list stops counting it.
