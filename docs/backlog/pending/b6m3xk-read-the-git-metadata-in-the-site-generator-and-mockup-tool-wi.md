---
title: Read the git metadata in the site generator and mockup tool without the git CLI
priority: p3
section: ralvaskills
topics:
    - sdk
    - git
---
`site/scripts/gen-data.mjs:123` calls `git` for the commit a page is built from, and `mockups/ui-proposals/2026-11-04/_tools/data.py:71` runs `git` for read-only metadata.

Action: for the Node script, keep the CLI or adopt `isomorphic-git` and record the decision; for the Python one, read it through `dulwich.repo.Repo`.

Done when: each call is converted or carries a recorded reason.
