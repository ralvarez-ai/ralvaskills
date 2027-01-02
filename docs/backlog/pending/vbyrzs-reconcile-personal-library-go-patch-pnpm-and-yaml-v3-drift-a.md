---
title: Reconcile personal library, Go patch, pnpm, and YAML v3 drift across repos
priority: p2
section: tech-debt
topics:
    - deps
    - drift
    - tooling
---
Cross-repo audit 2027-01-01 across 41 personal code repos found version drift:

- `go.ralva.dev/identity/v3`: 6 versions (`v3.9.0` -> `v3.16.0`)
- `go.ralva.dev/ralvapass/client`: 5 versions (`v0.31.0` -> `v0.35.0`)
- `go.ralva.dev/lib/db/postgres`: `v0.14.1` (27 `uns-platform` mods) -> `v0.17.0`
- `go.ralva.dev/lib/http/rest`, `lib/mcpserver`, `lib/rpc/connectrpc`: 4 versions each
- `@ralvarez-ts/tokens`: `^0.1.16` (`ui/packages/*`), `^0.1.18` (`ui/apps/storybook`), `^0.2.0` (10 sites/webs), `^0.3.0` (3 webs)
- `@ralvarez-apis/contracts`: `^0.29.0` (`ralvasend/web`) vs `0.30.0` (`ralvapass/web`)
- `packageManager`: `pnpm@11.11.0`, `pnpm@12.29.0`, or unset
- `go` directive: `1.27` (1), `1.27.2` (1), `1.27.3` (48), `1.27.4` (84), `1.27.5` (3)
- Both `gopkg.in/yaml.v3` and `go.yaml.in/yaml/v3` in the same `go.mod`: `autoreports`, `ralvabacklog`, `ralvadocket`, `ralvaskills`, `uns-platform/internal/{controlplane,unsrest}`

Done when active repos are brought onto aligned minor/patch ranges and dual YAML v3 entries are audited.

## Progress (2027-01-01)
- `vefx` moved to `go.ralva.dev/vefx` (`v0.2.0`) and `go 1.27.4`.
- `ralvafi` upgraded `go.ralva.dev/lib/obs` to `v0.3.0`.
