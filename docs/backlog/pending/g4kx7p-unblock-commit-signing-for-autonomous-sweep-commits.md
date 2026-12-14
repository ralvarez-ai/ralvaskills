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
