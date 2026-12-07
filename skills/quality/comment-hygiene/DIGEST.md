# Comment Hygiene (digest)

Audit overlong comments and docstrings in Go, Python and TypeScript. Report first, edit only after approval.

## Always-on rules
- Warn: line > 100 chars, run >= 4 lines, block or docstring >= 4 lines or > 240 chars. Severe: line > 160, run >= 8, block or docstring >= 10 lines or > 800 chars.
- Length is a signal, not a verdict. Read the preview before calling a finding real.
- Never flag directives (`//go:build`, `//nolint`, `# noqa`, `# type:`, `// @ts-`, `// eslint-`, `/// <reference`, `//#region`) or license and SPDX headers. They must stay verbatim.
- Exclude generated and vendored trees (`*.gen.go`, `*.pb.go`, `*_pb2.py`, `*.d.ts`, `gen/`, `dist/`, `vendor/`, `node_modules`, `.venv`, `.wt`).
- Code fences, config snippets and command examples inside a comment are documentation. Do not rewrap them.
- A comment explains why. If it narrates what the next line does, delete it or rename the symbol instead.
- Reflow, do not shred. A long run that is one sentence is rewrapped, not split into a word ladder.
- A comment longer than a screen is a document: move it to `docs/` or an ADR and leave a one-line pointer.
- Write the report to the OS temp dir as `comment-report-<timestamp>.md`, never into the repo unless asked.

## Hard constraints
- Propose only. Editing comments is a separate, user-approved pass, one file at a time, tests green between files.
- Never remove a license header, a directive or an exported symbol's contract line to satisfy a length rule.
- Do not mass-rewrite generated code. Fix the generator input or exclude the tree.

Invoke the full skill when: auditing comment length, trimming comment essays before a review, or wiring a comment gate into CI.

Full guide: invoke the comment-hygiene skill.
