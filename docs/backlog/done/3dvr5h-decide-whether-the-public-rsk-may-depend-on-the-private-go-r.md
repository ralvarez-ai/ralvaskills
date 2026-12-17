---
title: Decide whether the public rsk may depend on the private go.ralva.dev kits
priority: p2
section: ralvaskills
topics:
    - modules
    - release
---
ralvaskills is public and GPL-3.0, and it links three kit modules directly (`lib/term v0.74.1`, `lib/mcpserver v0.18.0`, `lib/fileio v0.2.0`) plus `lib/errkind`, `lib/lifecycle` and `lib/resilience` indirectly. In the `rsk` binary that is 19 of 431 packages (about 4.4 %), dominated by `lib/term` (13 packages); the domain code is its own.

Two problems:

- `mise.toml` sets `GOPRIVATE = "github.com/ralvarezdev/*"` only, so `task deps:check` (empty module cache, then `go mod download`) fails on a clean machine unless the developer's global env already names `go.ralva.dev/*`.
- If the kit modules are private (the estate's build notes say to set `GOPRIVATE=go.ralva.dev/*`, which implies they are), a public clone cannot build, `go install go.ralva.dev/ralvaskills/v3/cmd/rsk@latest` fails for outsiders, and conveying the GPL binary without the Corresponding Source of the linked kits is not compliant. If they are actually public, only the stale `GOPRIVATE` needs fixing.

Decide one of:

1. Publish the used kit modules (and their transitive `go.ralva.dev` deps) and document it.
2. Vendor or copy the 19 packages into this repo and keep it self-contained.
3. Keep rsk private and stop distributing it publicly.

Then fix `mise.toml` (name `go.ralva.dev/*`, or remove the line if the modules are public).

Done when the choice is recorded, `task deps:check` passes from an empty cache on a machine with no global `GOPRIVATE`, and the license story matches the choice. Origin: layout and reuse review 2026-12-17.
**2026-12-17: decided - keep rsk public; the kits are already public.** With no `go.ralva.dev` entry in `GOPRIVATE`, `task deps:check` resolves every module from an empty cache, and the three kit modules come from `proxy.golang.org` with sumdb verification, so an outsider can build the binary and the GPL Corresponding Source is available. `mise.toml` keeps `github.com/ralvarezdev/*` (private GitHub modules) and now documents why `go.ralva.dev` must not be added.
