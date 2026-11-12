---
title: 'Land the SKILLS.md imports the newer rsk wrote'
priority: p2
section: ralvaskills
topics:
    - rsk
    - git
related:
  - m4pnr7
---
A newer `rsk` writes the generated block, so `.rsk/CLAUDE.md` becomes the single import `@SKILLS.md` (it was empty, or `@../.claude/skills/docs-architect/SKILL.md`) and `.rsk/SKILLS.md` is re-rendered from the pinned digests. Nothing commits those files, so 22 repos and worktrees under `~/Dev` carry them uncommitted — found 2026-11-12 during the rename migration, and none of them is rename-related (no retired name is in any manifest).

Mostly `.rsk/CLAUDE.md` (18): `ralvadocket.wt/{split-backlog,generic-decisions,generic-ingest}`, `ralvapass.rename`, `ralvasend.rename`, `homelab-nats-apps`, `homelab.rename`, `private-repo/third-party/harbor-kit`, `private-repo/third-party/harbor-kit`, `private-repo`, `private-repo`, `private-repo`, and five `third-party/` trees under `private-repo` and `private-repo`. `.rsk/SKILLS.md` only: `private-repo/{third-party/openevolve-plc,release}`. Plus two tracked by other items: `private-repo`'s `rsk.mod` pin (m4pnr7) and `private-repo`'s `rsk.lock` (it ignores `.rsk` in git).

Committing an empty-to-`@SKILLS.md` import is safe: the file only points at a generated sibling. Decide per worktree whether `.rsk/SKILLS.md` is tracked there at all.
Done when no repo or worktree under `~/Dev` has an uncommitted `.rsk/CLAUDE.md` or `.rsk/SKILLS.md`, or the ones that stay uncommitted are named and justified here.
