---
title: Bring the consumer skill digests back under the 2000-token budget
priority: p2
section: ralvaskills
topics:
    - rsk
    - digests
---
Pinning `test-designer` in the 13 library repos and this one pushed every
generated `.rsk/SKILLS.md` past the budget `rsk` warns at: 2709 tokens here
against a 2000-token budget, 4625 in `repokit`. The warning fires on every
`rsk install` and `rsk pin`, so it is now noise in 14 repos.

Decide between three options before adding another skill anywhere:

- prune the pinned set (the digest is per pinned skill, and `repo-tooling-architect`
  alone contributes 766);
- make `DIGEST.md` shorter per skill, which is a registry-wide change;
- raise the budget, which needs a measurement of what the extra context costs.

The warning is correct today: the file is loaded on every session in every
consumer, so this is a token cost paid on each start.

Update 2026-12-29: the default budget was raised to 4000 tokens (`fae138e`, `internal/digest/digest.go` `BudgetTokens`), with `RSK_DIGEST_BUDGET` still overriding it. A scan of the 111 main checkouts with `.rsk/SKILLS.md` today finds 92 over 4000 tokens (largest: `wro-fe-2027` ~10002, `automation-labs-mando` ~7930, `automation-labs-agent-runtime` ~7677, `automation-labs-plc-workbench` ~7184, `ralvarez-kt/shared` ~7135, `ralvafi` ~7055, `identity` ~7028). The policy decision (prune pins, shorten digests, or keep the budget with warnings) is still open.

Decision 2027-01-01: keep `BudgetTokens = 4000` (with `RSK_DIGEST_BUDGET` override) and enforce the policy by **pruning pins to always-on core skills** (5 to 6 per repo), leaving situational reviewers/language guides installed in `[skills]` without pinning. Applied here by unpinning `test-designer`, `aeo-reviewer`, `seo-reviewer`, and `typescript-architect`, dropping `.rsk/SKILLS.md` from ~5827 to ~3719 tokens (under 4000). Consumer repo pin pruning rolls out separately alongside `rsk update`.
