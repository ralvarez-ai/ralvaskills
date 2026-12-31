---
title: Document Gradle 9 parallel ktlintFormat + ktlintCheck race in kotlin-architect
priority: p2
section: ralvaskills
topics:
    - kotlin-architect
---
## Resolution (2026-12-31)

Updated `skills/languages/kotlin-architect/SKILL.md` §8 to document running `ktlintFormat` and `ktlintCheck` (or `check`) sequentially on Gradle 9+ so check does not race before format finishes. Privacy check clean.
