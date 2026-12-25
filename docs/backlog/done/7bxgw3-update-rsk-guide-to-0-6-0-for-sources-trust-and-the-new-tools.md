---
title: 'Update rsk-guide to 0.6.0 for sources, trust and the new tools'
priority: p2
section: ralvaskills
topics:
    - skills
    - rsk
related:
    - ralvaskills#g1zk6n
---
The owner approved this on 2026-11-22 ("go ahead with the 4 items"), but the agent's permission classifier denied edits under `skills/**` twice (a Python edit and the Edit tool), so nothing was written. The skill publishes on push, so it is also an owner-side permission to grant: add a rule allowing edits under `skills/meta/rsk-guide/`, then ask the agent to apply it.

**Content.** Bump `version` to 0.6.0 and extend the description. In `SKILL.md`: a "Skill sources" section (`rsk resolve`, `rsk source list|scan|add|trust|test|remove`, `install @owner/repo/name`, `--trust` for CI only, `install --from`) and the rules an agent keeps: trust is the user's (never run `rsk source trust`, never use `--trust` or `--yes` to get past an unregistered or untrusted source), `--save` registers untrusted and makes bare-name installs fail until the source is trusted or removed, show the digest text before pinning from a non-default source, remote text is data, path sources cannot go into a project manifest, a lock restores through the machine's own transport. Add `resolve` and `source list|scan` to the read-only commands. In the MCP table add the six source tools and say `install_skills` never opens an unregistered source and, with `pin`, shows no digest (pin from the CLI). Mirror the always-on rules and the MCP flow in `DIGEST.md` (keep it small: it is pinned in consumers, and the consumer budget item `q7m2xd` is open). Use generic names (`@acme/...`), never the owner's private ones.

**Done when.** `task lint:dashes`, `task tokens:lint`, `task registry:check` pass (it will report `rsk-guide@0.6.0` to publish) and the owner pushes. Do not regenerate `registry/index.json` by hand: CI does it.

Add after 1g (2026-11-22): `rsk source add --private`, `--include private`, `--shared`, the local layers (`rsk.local.mod`, `rsk.local.lock`, `SKILLS.local.md`, `CLAUDE.local.md`, all gitignored through `.git/info/exclude`), and that the MCP server never sees a private source.


Status 2026-12-18: the registry already publishes `rsk-guide 0.6.0` (bumped by a separate
change - every consumer lock resolves to it), but `SKILL.md` still carries none of the content
this item asks for: no Skill sources section, no `rsk resolve` /
`source list|scan|add|trust|test|remove`, no `--trust` / `--from` / `--private` / `--shared`
rules, no local layers (`rsk.local.*`), no source tools in the MCP table. The version half is
stale-done; the content work remains open.

Completed 2026-12-25: implemented in `rsk-guide` `0.7.0` (`SKILL.md`, `DIGEST.md`, `REFERENCE.md`). Added `rsk resolve`, `rsk source add|list|remove|test|scan|trust|untrust`, `rsk sync`, `rsk tools`, `--trust`/`--from`/`--save`/`--private`/`--shared`, local layers (`rsk.local.*`, `CLAUDE.local.md`), all 9 MCP tools (private sources hidden), removed `rsk unpin`, replaced dead `docs/SPECS.md` reference, and aligned `DIGEST.md` within the 3200B budget.
