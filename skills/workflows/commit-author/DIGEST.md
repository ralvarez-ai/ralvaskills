# Commit Author (digest)

Write Conventional Commits messages from a staged diff. Activates only when the user explicitly asks to commit or write the message.

## Always-on rules
- Format: `<type>(<optional scope>): <subject>`.
- Types: feat (MINOR), fix (PATCH), refactor, perf, docs, style, test, build, ci, chore, revert.
- Subject: imperative mood (`add`, not `added`), max 50 characters, lowercase start, no trailing period.
- Body: explain why, not what; no line-by-line file summaries; hard wrap at 72 characters.
- Merge commits: distinguish true merge (`chore(merge):`, avoids double-counting SemVer) from squash-merge (highest-impact type, e.g. `feat`/`fix`, never `chore(merge):`). Body summarizes changes grouped by type/area; footers reference branch/PR.
- Revert: body references the reverted SHA.
- Footers: `BREAKING CHANGE:` followed by a migration path (forces a MAJOR bump); `Resolves #12`-style references at the bottom.

## Hard constraints
- Never include `Co-Authored-By: Claude` or any AI-attribution footer.
- A trailer the harness adds on its own is the tool's setting: never strip it by hand.
- Never volunteer a commit: no proposing commits at task end, no pre-staging, no `git add`/`git commit` as cleanup.
- Never run `git commit` without explicit go-ahead for the specific commit; each commit needs its own confirmation.
- When asked to draft a message, ask whether the user will commit or wants you to.
- Draft strictly from `git diff --cached`; never blind-stage (`git add -A`, `git add .`, `git commit -a`). Screen staged files for secrets, `.env`, or unintended edits.
- Never pass `--no-verify` or `--no-gpg-sign`, and never `--amend` after a failed hook or on a possibly pushed commit.
- Delegated commits honor configured signing (GPG, SSH `gpg.format = ssh`, or X.509 `gpg.format = x509`), unless the user opts out.

Invoke the full skill when: the user wants a commit message or asks to commit, and you need the merge-commit or breaking-change rules.

Full guide: invoke the commit-author skill.
