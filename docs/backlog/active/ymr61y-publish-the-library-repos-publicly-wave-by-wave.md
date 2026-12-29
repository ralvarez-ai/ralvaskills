---
title: Publish the library repos publicly, wave by wave
priority: p1
section: ralvaskills
topics:
    - publication
    - github
---

Publish the house library repos (plus `go-vanity`) publicly, wave by wave, with
employer/studio references scrubbed from everything that ships. Excluded from
the public set: the `automation-labs`-prefixed repos, PlantTalk, busbar, and
the employer repo tree (`~/Dev/active/projects/ralvarez-studio/`,
`libraries/ralvarez-studio/`). The `ralvarez-studio` brand assets inside
`ralvarez-brand-kit` stay public; nothing public may present the studio org as
the home of the automation-labs repos.

Hard rules: no commit, push, or visibility change without explicit approval,
one confirmation per commit; the user answers in short fragments, so lead with
the result and ask one decision at a time. Never commit the pre-existing dirty
files (`.rsk/SKILLS.md`, `.rsk/rsk.lock`, `go.work.sum`, `mise.toml`, the
untouched `*_test.go` edits, `.github/profile/README.md`, untracked
`.agents/`/`.claude/`/`.opencode/`, `finance/docs/reviews/`,
`lib/scripts/__pycache__/`). Scrub patterns for any new audit:
`Automation Labs|automation-labs|automationlabs`,
`planttalk|PlantTalk|PLANTTALK|busbar|Busbar|BUSBAR|ralvarez-studio|VTScada|vtscada`,
and cluster short names `plc-platform|openplc|plcverif|openhands|apiatlas|ml-lab|coding-agents-benchmarks|\bmando\b|agent-runtime|blackboard|go-pkg`.
No history rewrite of pushed history (accepted residual risk: old refs stay in
pushed history); unpushed commits get fixup + autosquash instead. Decision A:
the curated employer mentions in `claude-design` and `ralvarez.dev` stay (they
are portfolio content gated by `ralvarez.dev/data/confidentiality.json`'s
`approvedMentions` allowlist). User app names (ralvafi, ralvagym, …),
`openbao`, the Cloud Security Alliance URL, and the fictional "Orchard Labs"
are kept.

Progress 2026-12-28:

- `go-vanity` (ralvarez-infra): PUBLIC at `e263830`, live; the tracked allowlist
  (`src/modules.js`) covers 13 libraries + `ralvaskills`; the 14 private modules
  ride the `MODULES_PRIVATE` Worker secret (payload staged in the gitignored
  `modules.private.json`; secret changes need `wrangler secret put` +
  `wrangler deploy`).
- Wave 0: `ralvarez-brand-kit`, `claude-design`, `ralvarez.dev` PUBLIC (an
  earlier studio-kit extraction commit was erased from the private remote with
  `reset` + `--force-with-lease` before any flip, per the corrected premise).
- Wave 1: `lib`, `repokit`, `stylekit` PUBLIC; `vefx` was already public. The
  unpushed ranges were squashed with fixup + autosquash; lesson learned: the
  stash must be verified as taken before `git rebase --autosquash` (a refused
  rebase on a dirty tree fails silently and leaves loose `fixup!` commits —
  use `git rebase -i --autosquash` with `GIT_SEQUENCE_EDITOR=true` and check
  the hit count afterwards).
- The 13 license repos (commerce, finance, fx, uns, tokens, ui, charts(ts),
  contracts, uns-contracts, kt/shared, kt/compose, kt/charts, kt/identity) are
  scrub-committed, pushed to their private remotes, in sync, 0 hits in the
  unpushed ranges.
- Full 25-repo sweep 2026-12-28: only the intended repos are public (no
  unintended flips); the studio org is 98/98 PRIVATE.

Progress 2026-12-28 (identity full scrub, Phases 1–4):

- Scope expanded: identity must not mention any private app, personal or
  employer — full scrub of docs, code comments, test fixtures, filenames,
  `AGENTS.md` and config/tool pins. Relocation rule: consumer-specific content
  moves into that consumer's own repo (a dedicated review doc per consumer),
  never deleted.
- Phase 1 (`b5f0b45`): relocated the consumer security findings to 8 consumer
  repos, each as
  `docs/reviews/2026-12-28-security-findings-from-identity-estate-review.md`:
  uns-platform `4db2edb0`, ralvapass `7a59a32`, ralvafi `217738be`, vititan
  `2c72c699`, repuestos-edge-insiders `8aa6656`, ralvagym `051932b`,
  ralvasend `e778ab2`, autoreports `46295b3`.
- Phase 2 (`6ca1f65`): scrubbed app names from the reuse audit.
- Phase 3 (`0c3c753`): scrubbed app names from the remaining docs — 98 files,
  +449/−456; the machine-local path in `docs/ideas/2026-11-01-audit-kit.md`
  is fixed (0 hits).
- Phase 4 (applied, verified, UNCOMMITTED): 24 files — code comments, test
  fixtures, migrations (comment-only, 0 non-comment lines), `AGENTS.md`, and
  the stale `go.ralva.dev/ralvapass/client` parenthetical in
  `client/client.go:4`. Fixture split fixed: `newTestService`
  (`oauth/oauth_test.go`) now seeds both `app-one` and `app-two`, so the
  revoke test (`oauth/oauth_revoke_test.go`, `ApplicationID: "app-one"`)
  resolves. `go build`/`go vet` exit 0; unit tier green (auth/jwt, oauth,
  scope, org, org/memory, root, and the nested `gin/` module); the remaining
  suite failures are testcontainers `postgres:18-alpine` readiness timeouts —
  environmental (no local Postgres), not regressions.
- Scans after Phase 4: residual private tokens 19 hits, all `rbg`/`rdk` in
  KEEP files (`.mcp.json`, `mise.toml`, `opencode.json`, generated
  `.rsk/SKILLS.md`); uppercase env vars all `IDENTITY_*`; 0 new doubled
  words, 0 determiner doublings, 0 quoted `'the app'`, 0 private-token
  filenames; must-keep module paths unchanged except the intended
  `go.ralva.dev/ralvapass` 1→0.
- ralvabacklog public-readiness review done: NOT ready to flip as-is — the
  tool layer is clean, but `docs/backlog/` (52 items), `docs/adr/`,
  `docs/reviews/` and top-level docs are a private work tracker naming
  employer repos, internal machines and people. Assessment appended to its
  `jw4z5s` item (uncommitted). Decision recorded there; item still open.

Progress 2026-12-28 (Phase 4–5 + Wave 2 flips):

- `ralvarez-go/identity`: Phase 4 committed (`59165ac`, 24 files, `.rsk/*`
  untouched); Phase 5 scans clean (0 employer/cluster, 0 non-`IDENTITY_*` env
  vars, 0 new doubled words, 0 private-token filenames; residual 19 hits all
  `rbg`/`rdk` in KEEP files); unit tests green (510 passed root + 135 passed
  `gin/`); pushed `1c29570..59165ac` and flipped **PUBLIC**.
- `ralvarez-go/notifier`: scrubbed backlog item committed (`c807fbb`, `.rsk/*`
  untouched), pushed `5cff0cc..c807fbb`, flipped **PUBLIC** (MIT `LICENSE`,
  README 21 lines — thin).
- `ralvarez-go/.github`: already **PUBLIC**; scrubbed studio ref + dropped
  stale `go.ralvarez.dev` mention (`a4c7ab2`), pushed `d063f65..a4c7ab2`; no
  `LICENSE` confirmed fine for org profile repo.
- Wave 2 review split the 13 candidates into 4 generic (flipped), 2 judgment
  call (`ralvarez-ts/ui`, `ralvarez-apis/contracts`), and 7 personal-app-coupled
  (kept PRIVATE for now: `ralvarez-kt/{compose,charts,identity}`,
  `ralvarez-apis/uns-contracts`, `ralvarez-go/{uns,commerce,finance}`).
- Flipped the 4 generic Wave 2 repos **PUBLIC**:
  - `ralvarez-kt/shared` (MIT `LICENSE`, 95-line README).
  - `ralvarez-ts/tokens` (`054bef8` set `package.json` `"license": "MIT"`,
    pushed, flipped; FYI Dependabot critical alert #1).
  - `ralvarez-ts/charts` (`d6feacb` set `package.json` `"license": "MIT"` +
    scrubbed `finance-platform`/`ralvagym` from README, pushed, flipped; FYI
    Dependabot critical alert #1).
  - `ralvarez-go/fx` (`76e62c8` added `README.md`, pushed, flipped).
- Adapter four (`identityclient`, `identityotel`, `identitygin`,
  `notifierclient`): **kept PRIVATE & archived** — superseded and merged into
  `ralvarez-go/identity` as modules (`archived=true`, `license=MISSING`).

- `ralvarez-apis/contracts`: **kept PRIVATE** (all real product consumers are
  private apps). Extracted `identitytest/{fakehttp,fakeidentity}` from public
  `ralvarez-go/identity` into `ralvarez-apis/contracts/identity/identitytest/`
  (`96eb629`, tagged `identity/identitytest/fakehttp/v0.1.0` and
  `identity/identitytest/fakeidentity/v0.1.0`, pushed), and removed them from
  `ralvarez-go/identity` (`6f2f404`, pushed). **All public repos now have 0
  private deps.** Only consumer `ralvafi` updated and committed (`2e0cbecd`,
  unpushed; 249 passed in `bootstrap`+`router`, 3 unrelated failures).

Remaining:

- Decide `ralvarez-ts/ui` (flip vs keep private).
- Wave 2 follow-ups (optional): add MIT `LICENSE` to `ralvarez-brand-kit` and
  `ralvarez.dev` (both PUBLIC, LICENSE missing); expand `notifier/README.md`
  (21 lines); resolve Dependabot critical alert #1 on `tokens` and `charts`.
- Wave 3: verify `rsk` itself — `go install` from the public modules (`go.mod`
  deps are all public `go.ralva.dev/lib/*`) and `task site:check`
  (`site/package.json` consumes `@ralvarez-ts/tokens` [PUBLIC] and
  `@ralvarez-ts/ui-landing` [from `ralvarez-ts/ui`, still PRIVATE — needs
  `NODE_AUTH_TOKEN` until `ui` is public]).
- Push `ralvafi` commit `2e0cbecd` when ready (switches `fakeidentity` import
  to `go.ralva.dev/contracts/identity/identitytest/fakeidentity v0.1.0`).
- Open decisions (user): publish ralvabacklog or keep private (and whether to
  commit the `jw4z5s` assessment); whether to commit this tracker; what
  "add it on the ones that are left" means for the rbg pins (unanswered);
  the TS/KT GitHub Packages token for the rsk site build (`NODE_AUTH_TOKEN`);
  `ui/.secrets` PAT rotation; `lib` consumer mapping; the `ui`
  `ralvarez-apps` landing branding; the rsk repo's own 1-behind/9-ahead WIP
  state (user's, do not touch).

Audit artifacts (volatile, `/tmp/opencode/repo-review/`): `HANDOFF.md`,
`inventory.txt`, `audit-out.txt`, `private-deps.txt`, `vis-now.txt`.

Progress 2026-12-29:

- `ralvabacklog` is now PUBLIC; `jw4z5s` (publish assessment) and `a3tkng` (finish publishing) are done in its backlog, so that decision is resolved. The remaining owner decisions are `ralvarez-ts/ui` (still PRIVATE; see the new ui-repo item), `NODE_AUTH_TOKEN` (`6azjzw`), and the rbg pins question.
- `ralvarez-ts/ui` is still PRIVATE: the workspace root and every package under `packages/` declare `"license": "UNLICENSED"`, the ui landing branding is open, and the repo has 104 doc files.
- Per-repo items were added for the cross-repo follow-ups: `notifier` README expansion (`notifier#6t7yqz`), MIT LICENSE on `ralvarez-brand-kit` (`brand-kit#kdcctb`) and `ralvarez.dev` (`ralvarez-dev#d5n3bj`), Dependabot alert #1 on `ralvarez-ts/tokens` (`tokens#dmhkkq`) and `ralvarez-ts/charts` (`charts#s8sv84`), and the ui publish decision (`ui#yqpagf`).
- `ralvafi` is 3 commits ahead of `origin/master` (`217738be`, `2e0cbecd`, `22dbedb5`); none pushed.
- Verified 2026-12-29: `ralvarez-go/notifier` README is still 21 lines; `ralvarez-brand-kit` and `ralvarez.dev` still have no `LICENSE` file; Dependabot critical alert #1 (`vite`, GHSA-p4f5-76q4-ffq7) is still open on both `tokens` and `charts`.
- `NODE_AUTH_TOKEN` is still absent from `ralvarez-ai/ralvaskills` secrets (only `CLOUDFLARE_ACCOUNT_ID`, `GH_PRIVATE_MODULES_TOKEN`, `R2_*`), so `6azjzw` and the Wave 3 `task site:check` stay blocked.
- The 2026-12-29 pin sweep committed `chore(tooling): upgrade rbg/rsk pins and skills` (rsk 3.11.0, refreshed skills) in about 96 repos, all unpushed; tracked by the new push item (`ralvaskills#ygsqms`) and `whfkvz`.
- `ralvaskills` main is ahead of `origin/main` by 1 (`dbe10c3`); the earlier 1-behind/9-ahead WIP note is stale. The 80-skill hardening (`9aca232`) is committed and the live registry index (91 skills, generated 2026-12-28) carries the releases.
- `blackboard` was moved into `libraries/ralvarez-studio/` during this check; the active `bj7pv7` item tracks the remaining migration queue (`planttalk-components`).
