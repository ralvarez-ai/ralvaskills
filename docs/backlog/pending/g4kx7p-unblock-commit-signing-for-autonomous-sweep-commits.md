---
title: Unblock commit signing for autonomous sweep commits
priority: p1
section: test-sweep
topics:
    - sweep
    - git
---
Sweep agents cannot commit: commit.gpgsign=true in the sweep repos, and the GPG passphrase prompt (pinentry-gnome3 on :0) timed out for every agent until the key was unlocked on 2026-12-12. Commits then landed: planttalk (3), ralvafi (1), coding-agents (2), plc-workbench (6).

Decide before the next wave: keep signing and keep the key unlocked during sweeps, or set commit.gpgsign=false in the sweep repos only. The second needs an explicit yes from the owner. Agents must not turn signing off on their own.

Status 2026-12-18: the signing policy held through the whole 2026-12-18 sweep - the 114 `.rsk`
commits, the dependency commits and the backlog records all landed GPG-signed (`G`) with the
key unlocked; no agent fell back to `commit.gpgsign=false`. The owner decision (keep signing +
unlocked key vs disable in sweep repos) is still pending for future waves.

Progress (2026-12-26): Done — preflight `echo ok | gpg --batch --no-tty --clearsign` succeeded
outside the sandbox (`GPG_EXIT=0`). All 6 sweep commits (`tokens`, `ui`, `ralvapass`,
`automation-labs-busbar`, `automation-labs-busbar-py`, `vtitan`) landed GPG-signed (`G`) and
pushed cleanly to `origin`. Remaining — owner decision on permanent policy for unattended runs.

Update 2026-12-29: the GPG preflight `echo ok | gpg --batch --no-tty --clearsign` exits 0, and the 2026-12-29 tooling/backlog commits inspected are signed (`G`). The permanent policy decision (keep signing with the key unlocked during sweeps vs set `commit.gpgsign=false` in sweep repos only) is still the owner's.
