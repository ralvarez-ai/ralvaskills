# Comment Hygiene (digest)

Audit overlong comments and docstrings in Go, Python and TypeScript. Report first, edit after approval.

## Always-on rules
- Warn: line > 100 chars, run >= 4 lines, block or docstring >= 4 lines or > 240 chars. Severe: line > 160, run >= 8, block or docstring >= 10 lines or > 800 chars.
- Length is a signal, not a verdict. Read the preview before reporting a finding.
- Never flag directives (`//go:build`, `//nolint`, `# noqa`, `# type:`, `// @ts-`, `/// <reference`, `//#region`), license or SPDX headers, code fences, or generated and vendored trees.
- A comment explains why. If it narrates what the next line does, delete it or rename the symbol.
- Reflow, do not shred: a long run that is one sentence is rewrapped, not split into a word ladder.
- A comment over ~2000 chars or 30 lines is a document: extract it to `docs/` or an ADR and leave a one-line pointer. Do not condense it in place; shorter findings are condensed.
- Never move a contract: `Args`/`Returns`/`Raises`, a package doc's invariants, or a docstring a tool prints (`argparse(description=__doc__)`). Move the rationale, keep the contract.
- Write the report to the OS temp dir as `comment-report-<timestamp>.md`, never into the repo unless asked.
- Separators are decoration: keep the label, drop the run (`# -- x ----` -> `# x`), delete separator-only lines. `scripts/strip_separators.py` checks, `--fix` rewrites; never in directives, license headers, code or ASCII art.

## Hard constraints
- Propose only. Editing is a separate, user-approved pass, one file at a time, tests green between files.
- Never remove a license header, a directive, or an exported symbol's contract to satisfy a length rule.
- Do not mass-rewrite generated code. Fix the generator input or exclude the tree.

Invoke the full skill when: auditing comment length, trimming comment essays before a review, or wiring a comment gate into CI.

Full guide: invoke the comment-hygiene skill.
