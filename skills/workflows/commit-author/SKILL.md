---
name: commit-author
version: 1.13.1
description: Generate concise Conventional Commits messages from a staged diff. Enforces full type set, imperative subject lines, no AI co-author attribution. Use when user wants to commit, asks for a commit message, mentions "commit", or invokes /commit.
---

# Git Commit Standards

## 1. Format
* **Structure:** `<type>(<optional scope>): <subject>`

## 2. Allowed Types

Full Conventional Commits v1.0.0 type set (Angular convention):

| Type | When to use |
|---|---|
| `feat` | New feature for the user (MINOR in SemVer) |
| `fix` | Bug fix for the user (PATCH in SemVer) |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `perf` | Code change that improves performance |
| `docs` | Documentation-only changes |
| `style` | Formatting only, no code-meaning change |
| `test` | Adding or correcting tests; no production code change |
| `build` | Build system or external dependency changes (e.g. npm, go.mod, Dockerfile) |
| `ci` | CI configuration changes (GitHub Actions, pipelines) |
| `chore` | Maintenance tasks that don't fit elsewhere (no src/test changes) |
| `revert` | Reverts a previous commit; body must reference the reverted SHA |

## 3. Subject Line
* **Rules:** Use imperative mood (e.g., `add`, not `added`), maximum 50 characters, lowercase start, and no trailing period.

## 4. Body
* **Content:** Explain *why* the change was made, not *what* changed. Do not write line-by-line file summaries.
* **Formatting:** Hard wrap lines at 72 characters.
* **Prose review:** For a message that reads as filler or AI boilerplate, apply the rules in [unslop](../../meta/unslop/SKILL.md); the type, subject and trailer rules above still win.

## 4.1 Merge Commits
* **True merge commit (two or more parents, preserves branch history):** Keep `chore(merge): <subject>` (or the repo's required merge format) so SemVer tools such as `semantic-release` or `release-please` do not double-count commits already in history. Do not leave a bare `Merge branch '...'` message when the merge brings meaningful changes: summarize the aggregated changes in the body grouped by type or area, hard wrapped at 72 characters.
* **Squash-merge (single commit on the target branch):** Treat it as a regular commit using the highest-impact Conventional Commit type from the squashed changes (e.g., `feat`, `fix`, or a `BREAKING CHANGE:` footer). Never use `chore(merge):` on a squash-merge, because it silently suppresses SemVer bumps and changelog entries.
* **Footers:** Reference the merged branch or PR and any issues resolved by the combined work.

## 5. Footers
* **Breaking Changes:** Must begin with `BREAKING CHANGE:` followed by a migration path. Applies to any type and forces a MAJOR version bump.
* **References:** Append related issues at the bottom (e.g., `Resolves #12`).

## 6. Attribution
* **Do not add AI co-authorship.** Never include `Co-Authored-By: Claude` or any other AI-attribution footer. Commits belong to the human author who reviewed and approved the change.
* **Harness-added trailers are outside this skill.** Some tools append an attribution line on their own; this skill never writes one, and the message it drafts has none. If a project does not want the tool's line either, that is the tool's setting to change, not something to strip by hand.

## 7. Execution Protocol

* **User-initiated only.** This skill activates *only* when the user explicitly asks to commit - phrases like "commit this", "write the commit message", "let's commit", or invoking `/commit`. **Never volunteer to commit unprompted.** Don't propose commits at the end of a task, don't pre-emptively stage files, and don't run `git add` / `git commit` as cleanup after other work.
* **Consent to execute.** When asked to draft a commit message: ask whether the user will run the commit themselves or wants you to. **Never run `git commit` without explicit go-ahead** for the specific commit being created.
* **Scope per ask.** Permission to commit one set of changes is not blanket permission for future commits in the same session.
* **Staged diff only.** Draft commit messages strictly from `git diff --cached` (and `git diff --cached --stat`). Never blindly stage (`git add -A`, `git add .`, `git commit -a`); stage explicit paths only when asked. Before committing, screen staged files for secrets (keys, tokens, `.env`), scratch files, or unintended edits, and stop if any are found.
* **Hooks and history safety.** Never pass `--no-verify` or bypass commit hooks when a check fails; fix the cause or report the failure and wait. Never run `git commit --amend` after a failed hook (it rewrites the previous commit) or on a commit that may already be pushed; create a new commit instead unless the user explicitly asks to amend an unpushed commit.
* **Signing:** Delegated commits must honor configured commit signing (GPG, SSH via `gpg.format = ssh`, or X.509 via `gpg.format = x509`), unless the user explicitly opts out. Never pass `--no-gpg-sign` or override `commit.gpgsign` to bypass a signing failure; report the error instead.
