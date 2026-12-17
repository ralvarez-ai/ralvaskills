---
title: 'Check the video skills'' other files against the 2026-11-25 update'
priority: p3
section: ralvaskills
topics:
    - skills
    - review
---
The update changed `explainer-designer`, `manim-architect`, `remotion-architect` and `narration-writer`. `LEARNERS.md`,
`CONVERSATIONAL.md`, `FRAMEWORK.md`, `STACK.md`, `demo-script-designer` and `narration_lint.py` were not read, and may still
say that the last scene lists what was not checked, sample at 85 percent, or morph text.

Done when: each file was read, a conflict is fixed or noted, and the versions are bumped if anything changed.

Origin: the video skills update of 2026-11-25.

**2026-12-17: checked, no conflict.** LEARNERS.md, CONVERSATIONAL.md, the two STACK.md files, FRAMEWORK.md and narration_lint.py were read against the 2026-11-25 conventions (maturity tags, the stable last frame, cue order, the 80% dial). None still asserts the retired ones, and the only "morph" mention is correct manim usage (`TransformMatchingShapes`). demo-script-designer needed nothing. No versions bumped.
