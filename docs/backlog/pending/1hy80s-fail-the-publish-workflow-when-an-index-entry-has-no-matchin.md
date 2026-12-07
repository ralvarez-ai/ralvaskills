---
title: Fail the publish workflow when an index entry has no matching release
priority: p1
section: ralvaskills
topics:
    - registry
    - ci
---
The publish workflow gates release creation on `dist/new-versions.json` being non-empty, which is a diff against the committed `registry/index.json`. Committing a locally generated index with bumped versions makes the diff empty: the run reports success, creates no GitHub release, and still deploys the index. Consumers then get HTTP 404 from `rsk update`, which only warns and says "All installed skills are up to date" (run 45483659393 hit this).

Action: after generating, assert that every version in the new index has a tag and a release asset, and fail the job when one is missing. A second guard would be to derive the release list from the index entries new in this push rather than from the working-tree diff alone.

Acceptance: a commit that bumps a skill version and the index together either publishes both or fails the workflow with the missing tag named.
