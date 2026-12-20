---
title: 'Mockup estate: finish the gate and lifecycle follow-up'
priority: p3
section: ralvaskills
topics:
    - mockups
    - maintenance
    - ci
---
Done 2026-12-20: mockup-architect 1.5.0 pinned in the 19 repos that hold mockups; ralvafi pruned from 38.9 to 19.3 MB (109 unreferenced tracked captures committed in `6f76545c`); insiders's ignored captures pruned 43 MB; `mockups:check` added to all 19 Taskfiles (checker vendored in `mockups/_shared/v1/`, changed rounds only, hooked into lint/check/ci/verify/ci:local); ralvaskills 11-04 gained its gallery and README; blackboard 12-01 gained project/preview galleries and a `.check-baseline`; insiders 12-19 link errors fixed. Every gate passes.

Lifecycle 2026-12-20: the nine round READMEs that lacked a status got one (ralvaskills 11-06; ralvafi claude-design 10-23; ralvadocket sharp 11-07/11-21 and legacy 11-04; ralvagym archive 10-05 and proposals 10-24/11-12; blackboard planttalk-adoption 12-01), with superseded_by where the README records the successor. Duplicates: every group except insiders's 2026-12-19 set sits in frozen rounds and stays; the insiders set spans five active rounds and 100+ references, so it needs a dedicated pass with Playwright/axe rather than a blind refactor.

Archives 2026-12-20: the nine superseded rounds left in place were moved to `mockups/archive/` (ralvasend 4, ralvadocket 2, ralvapass 1, openhands-plc 1, benchmarks 1), with the root indexes and doc links updated; ralvasend 10-20 gained its missing notifier gallery. All touches gates pass.

Checker 2026-12-20: mockup-architect 1.6.0 adds the root README check and `--baseline` (auto-reads `<root>/.check-baseline`). The 19 vendored copies are updated, 1.6.0 is published, and the 19 repos are re-pinned with every gate passing.

Root indexes 2026-12-20: added where missing (ralvaskills, esbmc-iec-oracle, plc-workbench) and backfilled the unlisted rounds in ralvafi plus the oauth round in ralvapass. The checker still does not enforce the root README.

Remaining: roll the `.check-baseline` support past blackboard or accept the drift; the vendored checker copies need re-copying on a skill bump; teach the checker the root README (skill change and re-pin); archive/drop decisions for the superseded rounds; insiders shared-asset consolidation; browser sweep since 12-14; nothing is pushed.
