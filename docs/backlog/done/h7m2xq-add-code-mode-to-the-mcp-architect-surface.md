---
title: 'Add Code Mode to the MCP architect surface'
priority: p3
section: ralvaskills
topics:
    - mcp-architect
---
`mcp-architect` 2.7.0 → 2.8.0: a Code Mode section (§3d) and a new `SURFACES.md` companion instead of growing `RECIPES.md`. `SURFACES.md` carries the surface-layout catalogue (direct list, catalog + `list_changed`, split endpoints, resource-first, search + execute, Apps panel, thin proxy) and the Code Mode detail: the `search` and `execute` contracts, sandbox limits, credential-free proxy bindings, the runtime table (Deno, QuickJS/WASM, `isolated-vm`, Starlark, Yaegi, ephemeral container), when adoption pays, the migration path and the adversarial test set. `DIGEST.md` gained one sentence inside the existing budget line and stays at the 40-line cap.

Commit `601e3ef` on `main`; `task registry:check` reported `v2.7.0 -> v2.8.0` ready, the digest, dash and separator checks passed. Publish Registry run `50845574323` succeeded (59s), `mcp-architect@v2.8.0` is a GitHub release (2026-12-21T16:25:41Z) and the bot committed the index as `49bac48`.

`2.8.1` (`19f63f0`, run `50847141274`) adds per-connection surface selection to `SURFACES.md`: one endpoint and one catalog, the surface picked by a query flag (Cloudflare's `?codemode=false`: ~244k tokens of 1:1 tools against ~1k for the default `search` + `execute` across ~2,500 endpoints), a header or `_meta`, with the rules for unforked authorization, the lean default, a proxy that pins the URL, and testing both surfaces alike.

`2.8.2` (`960e5ce`, run `50850984176`) adds endpoint families: a complete principal endpoint plus optional focused ones split by capability, with one catalog, disjoint groups, a distinct OAuth audience per URL, per-endpoint budgets, and the pairing with the surface flag (the family decides who connects, the flag what surface it renders). All three versions were rolled out to the 20 repositories that install the skill and to the global claude-code and opencode installs.

`2.9.0` (`c56f510`, run `50862077240`) adds "Choosing the transport per feature" to §7: stdio when the feature needs the host (filesystem, devices, environment), Streamable HTTP when it is a shared backend operation, a mixed feature is stdio with an environment token, a host-touching feature is never served over HTTP, and the surface splits, not the process. Rolled out to the same 20 repositories and the global installs.
