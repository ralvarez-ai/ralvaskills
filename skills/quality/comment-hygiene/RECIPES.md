# Comment Hygiene - recipes

Commands for the audit. Defaults live in `SKILL.md`; change them with flags, not by editing the
scripts.

## 1. Scan

Go and Python (pure Python 3.11+, no dependencies):

```bash
python3 scripts/audit_comments.py --root . --format md --out /tmp/comment-report.md
python3 scripts/audit_comments.py --root . --tracked-only --fail-on severe
```

TypeScript and TSX (needs `typescript` resolvable):

```bash
node scripts/audit_comments_ts.mjs --root . --format md --out /tmp/comment-report-ts.md
node scripts/audit_comments_ts.mjs --root . --typescript ./node_modules/typescript --fail-on severe
```

Both, into one file:

```bash
python3 scripts/audit_comments.py --root . --format tsv --out /tmp/comments.tsv
node scripts/audit_comments_ts.mjs --root . --format tsv --out /tmp/comments-ts.tsv
```

## 2. Useful flags

| Flag | Effect |
|---|---|
| `--root DIR` | Scan another root; repeatable |
| `--tracked-only` | Only `git ls-files` output (Python script) |
| `--dedupe` | Skip files whose content was already scanned (worktrees, copies) |
| `--exclude NAME` | Skip a directory name; repeatable |
| `--format text\|md\|tsv` | Output shape |
| `--out FILE` | Write to a file instead of stdout |
| `--fail-on severe\|warn` | Exit 1 for CI |
| `--baseline FILE` | Suppress findings whose fingerprint is in the file |
| `--write-baseline FILE` | Write the current findings as a baseline and exit 0 |
| `--baseline-min LEVEL` | Lowest level written to the baseline (default `warn`) |
| `--line N`, `--run N`, `--block-lines N`, `--block-chars N` | Warning thresholds |
| `--doc-lines N`, `--doc-chars N` | Python docstring thresholds |
| `--severe-line N`, `--severe-run N`, `--severe-block-lines N`, `--severe-block-chars N` | Severe thresholds |
| `--move-chars N`, `--move-lines N` | Extract-to-docs thresholds (default 2000 chars / 30 lines) |

## 3. Triage checklist

1. Drop directives and license headers by eye even though the scripts filter them; a new directive
   form appears regularly.
2. Drop generated and vendored files. If a tree is generated, add it to the exclude list instead of
   reading it.
3. Merge findings per symbol. Three long comments in one function is one finding.
4. Rank by severe first, then chars. Read the preview before writing the report.
5. Report to `/tmp`, never into the repo unless asked.

## 4. Native secondary gates

The scripts catch comment shape; these catch line width and doc style. Wire them only after the
script is in place.

| Language | Tool | Config |
|---|---|---|
| Go | `golangci-lint` | `lll` (line length 100/120), `godot` (comment punctuation) |
| Python | `ruff` | `E501` line length; `pydocstyle` rules `D` |
| TypeScript | ESLint | `max-len`; `eslint-plugin-jsdoc` (`max-lines-per-description`, `require-description`) |

Do not enable `lll`/`max-len` with a column above 120 and then also ban lines over 100 in review.
Pick one width per repo.

## 5. CI wiring

Fail only on severe, warn otherwise:

```yaml
- name: Comment hygiene
  run: |
    python3 skills/quality/comment-hygiene/scripts/audit_comments.py \
      --root . --tracked-only --fail-on severe
```

For TypeScript:

```yaml
- name: Comment hygiene (TS)
  run: |
    node skills/quality/comment-hygiene/scripts/audit_comments_ts.mjs \
      --root . --typescript ./node_modules/typescript --fail-on severe
```

Start in report-only mode for a month: run with `--format md --out`, upload the file, fix the top
findings, then turn on `--fail-on severe`. For a repo with existing debt, commit a baseline instead:

```bash
python3 scripts/audit_comments.py --root . --tracked-only --write-baseline .rsk/comment-baseline.txt
# commit .rsk/comment-baseline.txt
python3 scripts/audit_comments.py --root . --tracked-only --baseline .rsk/comment-baseline.txt --fail-on severe
```

Fingerprints are path + kind + normalised text, so moving code above a comment does not resurrect it
and rewording one is a new finding.

## 6. Tests

```bash
bash tests/run.sh
```

Set `TS_PATH` to a `typescript` package when it is not resolvable from the skill directory.

## 7. Fixing

- One file per change. Re-run the scan after each file and report the delta.
- Never move a comment into a different scope while trimming it.
- A `move` finding is a document: extract the body to `docs/<topic>.md` (or an ADR for a decision),
  keep the exported symbol's first line and its contract, and leave a pointer such as
  `// Design: docs/adr/0007-state-machine.md`. Do not condense a `move` in place.
- A `warn` or `severe` finding is condensed in place: keep the contract and the caveats, drop the
  restated rationale.
- Keep exported symbol contracts: Go doc line starts with the name, Python docstring keeps the PEP
  257 summary, TypeScript JSDoc keeps `@param` and `@returns`.

## 8. Separators

```bash
# report (exit 1 when any is left)
python3 scripts/strip_separators.py --root . --tracked-only
# rewrite in place
python3 scripts/strip_separators.py --root . --tracked-only --fix
```

Full-line comments only: a label survives, the run goes, and a line with nothing else is deleted.
Block comments are rewritten as a block, so a banner's opener is never deleted out from under its
text. Directives, license headers, code lines and ASCII art (`+----+`) are left alone. Wire the
check where the other comment gates run, next to `audit_comments.py`:

```yaml
# .github/workflows/ci.yml
- run: python3 scripts/strip_separators.py --root . --tracked-only
```

In a Go-only repo without this skill, `go-architect`'s
`assets/check-no-separator-comments.sh` is the standalone equivalent (box-drawing runs only).
