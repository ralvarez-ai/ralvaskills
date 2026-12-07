---
title: Roll out the oasdiff CI gate once the branch findings are triaged
priority: p2
section: ralvaskills
topics:
    - rsk
    - ci
    - openapi
---
`rest-api-architect` 1.2.4 and `api-contract-reviewer` 1.2.0 now tell projects to gate OpenAPI changes with `oasdiff breaking origin/main:<spec> <spec> --fail-on ERR`. No repo wires it yet; the 25 specs under `~/Dev/active/projects` that carry a contract have no diff gate, only lint and snapshot tests where they exist.

Action: add one workflow step (or Taskfile task) per repo that owns a contract, pinned to an oasdiff version, after the eight branches below are resolved so the first CI runs are green. Keep `redocly lint` for style; `oasdiff validate` only checks spec validity.

Acceptance: a PR that removes a path or a required response property without a major version bump fails CI in each repo that has a published contract.
