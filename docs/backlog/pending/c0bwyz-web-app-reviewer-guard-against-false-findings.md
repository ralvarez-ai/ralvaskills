---
title: 'web-app-reviewer: guard against false findings'
priority: p2
section: ralvaskills
topics:
    - web
    - web-review
---
## Why

In 22 reviews, small-model reviewers reported things that were not true: focus rings read before the transition ended, error states judged missing before request retries finished (and once the opposite), scroll containers with a fade reported as clipping, and deliberate behaviour reported as bugs.

## Done when

The skill says to wait past transitions and retries before reading state, to confirm focus claims with a screenshot, and to check the code before reporting.

From the web review of 2026-12-09 and 10.
