# Guardrail Builder (digest)

Turn a repeated agent mistake into enforcement, highest level first, and keep a rule-to-enforcer table.

## Always-on rules
- A mistake class counts once it has happened twice; find them in commits, reverts, review comments and workaround comments.
- Fix at the highest level that works: 1 architecture (one owner, one way, hide internals, delete copyable old code), 2 types, then a lint or CI check whose error names the fix (per-file baseline ratchet for legacy code, never a global count), 3 a behavior test, 4 docs last and only for judgment calls.
- Fix after user approval (one change set per class; never commit without explicit confirmation). Prove each check fails on a real past mistake AND passes valid edge cases; run the same command locally and in CI.
- Exceptions sit on the offending line with reason, expiry date, and human approval, enforced mechanically by a check that fails on expired dates.
- Keep a rule-to-enforcer table in `AGENTS.md`. A rule with no enforcer that was broken again is a repeat: fix it at a higher level in the same change.
- Configuration beats instructions: setting, then hook, then a sentence.

## Hard constraints
- Do not add a docs-only rule when a lint or type can enforce it.
- Do not bypass checks with bare inline suppressions (`nolint`, `noqa`, `@ts-ignore`) or by weakening/deleting rules.
- Do not keep a rule whose mistake can no longer happen.

Invoke the full skill when: the operator corrects the same mistake twice, or asks to harden a repo against agent mistakes.

Full guide: invoke the guardrail-builder skill.
