---
title: Automate the per-repo audit scan for all three languages
priority: p2
section: test-designer
topics:
    - skill
    - sweep
---
The scan in RECIPES section 7 covers TypeScript and Python test patterns. It has no Go checks for sleeps by name and no per-repo summary.

Action: Extend the scan with Go (time.Sleep in *_test.go, testify and mock use) and a summary line per repo for the tracker.

Acceptance: Running the scan on a Go repo and a TS repo gives a comparable one-line summary each.
