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

## Progress 2026-12-17

Implemented in `2035f28` (`ci(publish): harden the index and Pages deploy`): a "Verify index entries
have releases" step checks each `(skill, version)` in `dist/index.json` for its tag, a release on that
tag and the `<name>-v<version>.tar.gz` asset, with whole-line exact-field matches, and fails with
`::error::`. Checked against the live 386-entry index (exit 0) and a doctored entry (exit 1). Left open
until one real publish run is green.

## Outcome 2026-12-17

Verified by a real green publish run (`workflow_dispatch`, run 50155650882): the guard caught the missing releases when the index was committed ahead of them (run 50155340722 failed naming each missing tag), then after restoring the previous index the dispatch created the three releases, verified every entry, uploaded and deployed the Pages artifact, and committed the index back (`5bcdb15`). `https://skills.ralva.dev/index.json` serves docker-architect 1.7.1, mcp-architect 2.6.1 and test-designer 1.6.2.
