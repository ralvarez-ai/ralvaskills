---
title: Record the 2026-12-28 cross-skill anchor repair
priority: p3
section: ralvaskills
topics:
    - skills
    - links
---
Durable state record for the cross-skill anchor repair, committed
2026-12-28 (de1042c).

What: heading anchors containing " - " slug to a triple dash on
GitHub, but 73 links were written with a double dash and one
ui-ux-architect link dropped a word (#2-tailwind-4-theme-design-
tokens -> #2-tailwind-4-theme-inline-design-tokens). Broken anchors
404 on GitHub's renderer while reading fine locally, so the drift
went unnoticed.

Scope:
- All 446 anchored markdown links under skills/ scanned fence-aware
  against github-slugger (the slugger GitHub uses); 74 problems,
  zero ambiguous matches.
- 73 dash-count repairs across 23 skills (heaviest: mcp-architect
  15, react-architect 8, api-contract-reviewer 7); 1 word-drop
  repair in ui-ux-architect/SKILL.md.
- 23 patch bumps per the link-fix convention (680e23d precedent);
  registry preview confirms 26 ready (this wave plus the
  sitemap/wireframe minors).
- The scanner/fixer scripts were /tmp scratch, not committed; a
  permanent gate (task lint or CI) is an open option, not yet an
  item.

Re-verify: re-run the github-slugger anchor scan over skills/
(expect 0 problems); task lint's gosec failures in internal/ are
pre-existing on HEAD and unrelated to this wave.
