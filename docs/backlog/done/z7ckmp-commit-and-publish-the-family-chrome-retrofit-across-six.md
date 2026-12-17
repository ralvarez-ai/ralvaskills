---
title: 'Commit and publish the family chrome retrofit across six repos'
priority: p1
section: ralvaskills
topics:
    - git
    - family
    - site
---
Only `claude-design`'s first commit is in. The per-repo halves now live in their own backlogs: `ralvafi`, `ralvapass`, `ralvasend`, `ralvadocket` and `ralvarez-brand-kit`. What remains here is this repo's part: the family credit, `mockup-architect` 1.0.0, the design doc and the count 58 → 59. ralvagym is clean: its
review and changelog are committed, and its local `main` is 32 commits ahead of origin.

Per-repo go-ahead is the owner's; nothing is committed or pushed without it. The trees hold work from earlier
sessions too, so stage by path, never `git add -A`: ralvafi already had `Taskfile.yml`,
`internal/financemcp/install.go` and `spikes/wails-desktop/build/android/overlay.json` modified; ralvapass,
ralvasend and ralvadocket carry unrelated site and mockup edits. Generated files travel with their generator
(`a-palettes.html`, ralvapass `index.html`, palettes `index.html`).

In this repo, regenerate `registry/index.json` first (`sykdrq`): a push to `main` publishes `skills/**`. Commits
are signed, author Ramón Álvarez, body explains why, no co-author trailer.

Done when each repo has one commit that `git status` shows clean for, and ralvaskills is pushed after the index
regeneration.

Update 2026-11-06: the ralvaskills tree is committed (family credit, `mockup-architect`, design doc, count 60, the digests and the compaction pass, one commit per concern, no trailer); only the push is left, tracked in the release item. The other five repos are unchanged.

Update 2026-11-08: the ralvaskills push is out (`e3e812d`, `backend-performance-architect` 1.0.0); its publish run and the 61-skill count gate are tracked in `b8p4rw`. The other five repos are still unchanged, so this item stays open for them.

## Outcome 2026-12-17

Closed: ralvafi landed earlier (`1a24ac00`); ralvadocket already had `1929fd6` and `06908e0`; ralvasend had `54402fa` and `984affe`; the remaining uncommitted halves landed today as ralvapass `c9db8bb` (preview bar across the 2026-10-18 and 2026-10-26 mockup rounds) and ralvarez-brand-kit `90b2a8e` (`CHANGELOG.md`). Each repo's backlog item closed with it.
