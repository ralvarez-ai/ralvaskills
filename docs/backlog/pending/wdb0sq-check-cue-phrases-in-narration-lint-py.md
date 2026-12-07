---
title: 'Check cue phrases in narration_lint.py'
priority: p3
section: ralvaskills
topics:
    - skills
    - narration
---
`narration-writer` 2.1.0 says a cue phrase is chosen with the sentence, unique in its scene and in the order of the
pictures, but `scripts/narration_lint.py` does not check it. Add an optional `cues` list per scene to the script format and a
check that each phrase is a substring, appears once, and follows the order of the list.

Done when: the lint fails on a missing, repeated or out-of-order cue, with a test, and RECIPES.md documents the field.

Origin: the video skills update of 2026-11-25.
