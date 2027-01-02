---
title: Centralize mockups/_shared/v1 tooling instead of copying across 11 repos
priority: p2
section: tech-debt
topics:
    - reuse
    - mockups
    - cli
---
114-repo duplication audit 2027-01-01 found:

- `mockups/_shared/v1/check_mockups.py`: 11 exact copies
- `mockups/_shared/v1/{mockup.css,pv-bar.css,pv-bar.js,tokens.css}`: 4 exact copies
- `mockups/_shared/v1/verify-mockup.mjs`: 4 copies (2 drifted variants)

Replace vendored copies with one versioned CLI or package (e.g. run directly from the installed skill or `@ralvarez-ts/mockup-kit`).
