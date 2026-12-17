---
title: Add the task check aggregate
priority: p2
section: ralvaskills
topics:
    - tooling
---
Every sibling app and library has `task check` (vet, tests and the lint gate); this repo has `lint`, `deadcode`, `paths:check`, `registry:check` and several `lint:*` tasks but no aggregate, so the operating rule "run task check before declaring work done" cannot be followed here.

Add `check:` that runs `go vet ./...`, `go test ./...` and the lint tasks, and make CI call it.

Done when `task check` is green on a clean tree. Origin: layout and reuse review 2026-12-17.