---
title: Add vitest workspace tiering to the react-architect skill
priority: p3
section: ralvaskills
topics:
    - skills
    - testing
---
The 2026-12-18 test-restructuring audit left one skill gap: `react-architect` lacks
vitest workspace tiering. `skills/frameworks/react-architect/SKILL.md` §10 Testing names
Vitest/RTL/Playwright/axe-core but gives no tiering guidance — no unit-vs-e2e split, no
Vitest `pool` rules, no readiness-gated e2e.

Add a tiering subsection consistent with test-designer (two tiers, no time-based waits,
injectable clocks) and typescript-architect (Vitest `pool: threads|forks`; `vmThreads`
leaks under jsdom). Publishing note: bump the skill version in the frontmatter — pushing
`main` auto-publishes it.
