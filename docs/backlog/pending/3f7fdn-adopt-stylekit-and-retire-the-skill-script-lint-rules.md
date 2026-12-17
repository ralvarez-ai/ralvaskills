---
title: Adopt stylekit and retire the skill-script lint rules
priority: p3
section: ralvaskills
topics:
    - tooling
---
`lint:oneliners` and `lint:names` run shell scripts from the go-architect skill assets (`check-no-oneline-functions.sh`, `check-no-dash-names.sh`), while the sibling repos use `go.ralva.dev/stylekit`, which already enforces the one-line body rule (and more) over the AST with a baseline.

Adopt `stylekit` (after `stylekit.Gate` exists) and delete the two script invocations, or record why the skill scripts are the source of truth here.

Done when one gate runs the rules. Origin: layout and reuse review 2026-12-17.