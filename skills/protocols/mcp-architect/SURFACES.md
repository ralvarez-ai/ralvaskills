# MCP surface layouts

Companion to [SKILL.md §3c](SKILL.md#3c-tool-surface-economy---the-loaded-cost-of-a-tool-list) and [§3d](SKILL.md#3d-code-mode---search--execute-instead-of-a-long-tool-list). The tool list is a budget, and there is more than one shape to spend it on. Pick the shape by four numbers: how many operations you have, how large the responses are, how often the agent chains steps, and what your hosts can render.

## Tool surface economy rules (§3c)

Every tool definition - name, description, input schema, output schema, annotations - is sent to the client and sits in the model's context before it calls anything. Treat the tool list as a budget, not an API mirror.

- **Cost model:** a tool with real schemas costs roughly 1k tokens (3.5-4 KB of JSON); a resource listing costs 50-80 and its content is paid only when read. Eighty tools spend ~80k tokens before the agent's first action, and selection accuracy falls as near-identical `list_*`/`get_*` names accumulate.
- **Budgets:** past ~20 tools, add the catalog and invariants below. Past ~30 tools or ~35k tokens on one surface, split it into separate endpoints. If a handful of tools pass ~1k tokens each, the schemas are the problem, not the count: share `$defs`.
- **Trim the output schemas:** the model reads a result's `content[]` text, not the `outputSchema`; only the client validates against it. Strip `description`, `title` and `examples` from output schemas (constraints stay), and hoist every referenced file once into the tool's `$defs` instead of inlining it per use. A large type repeated across many output schemas may be listed as `{"type": "object"}` if the server checks each answer against the full contract before sending it (a client generating types from `outputSchema` loses that type's fields). Input schemas and tool descriptions keep their prose: they are what the model reads to call correctly.
- **Budget the bytes in a test:** connect a client, `tools/list`, marshal, fail past a byte cap set just above today's size; on failure log input and output bytes per tool. A raise is a decision, recorded next to the constant.
- **Defer tools with `list_changed`:** a server may open with a minimal set and send `notifications/tools/list_changed` when a workflow adds more; clients re-fetch `tools/list`. Only pays off where the client re-lists - keep the tools a cold session needs always registered.
- **Merge before you add:** a new tool is justified only if no existing tool answers it with an argument. Safe folds:
  - a read another read already answers -> drop it and add an `id` filter to the list;
  - CRUD over a tiny ordered config list -> one replace-all tool;
  - analytics over stored rows -> an aggregate/report key, not a tool;
  - a sub-resource of a parent the client already fetches -> a field on the parent;
  - a lifecycle pair (`set`/`clear`) -> one call with an empty value;
  - a second source for an existing `diff`/`apply` pair -> one argument, not a second family.
- **Never merge** a read-only tool with a destructive one, two previews with different payloads, or per-entity CRUD into a generic `write(entity, op)`. The extra tools carry the per-action descriptions and hints that make selection safe.
- **Resources are cheaper, not free:** they carry no JSON Schema, so they suit small, read-mostly, unfiltered collections; content is paid on read, and some hosts only surface resources the user attaches. Keep the list tool until the client is known to read resources.
- **Splitting is additive (or strictly disjoint):** every tool belongs to one owner group in the catalog. When splitting an existing endpoint, keep its tools on the original path and put new domains on new endpoints. Share one caller-keyed state store so the active profile/context follows the agent across endpoints, and build the server graph once at startup rather than per request.
- **Catalog and invariants:** one file names the tools per group. Tests assert group == catalog, groups are disjoint, every tool declares its hints, and each endpoint's instructions cite only its own tools. Docs quote the catalog, never a hand-written count.

Audit procedure, merge checklist and Go skeleton: [RECIPES.md §14](RECIPES.md#14-tool-surface-audit) and [RECIPES_GO.md](RECIPES_GO.md#tool-surface-audit-skeletons-go).

## The shapes

| Layout | What the client sees | Fixed context cost | Good when | Main cost |
|---|---|---|---|---|
| Direct tool list | N named tools with schemas | ~1k tokens per tool with real schemas | Up to ~20 narrow operations | Selection accuracy falls as names accumulate |
| Catalog + defer | A minimal set, more via `tools/list_changed` | Small until a workflow loads more | A cold session needs few tools | Only pays off in clients that re-list |
| Split endpoints | One MCP endpoint per domain | A budget per endpoint | Past ~30 tools or ~35k tokens on one surface | One caller-keyed state store across endpoints |
| Resource-first | Resources plus a few tools | Tens of tokens per listing | Small, read-mostly, unfiltered data | Some hosts surface only attached resources |
| Search + execute (Code Mode) | Two tools: `search`, `execute` | ~1k tokens total | >15-20 operations, large responses, chained steps | You now own a sandbox |
| Apps panel | A tool plus a `ui://` resource | One resource URI per tool | The result benefits from a visual | Uneven host support; the text path still must be complete |
| Thin proxy | A curated subset of a REST/gRPC API | Depends on the curation | You already have the API and a client | Curating for LLM safety is the work |

The shapes compose. A common mature server is split endpoints, a catalog with tests, a handful of direct tools for the hot paths, and `search` + `execute` over the long tail.

## Choosing the surface per connection

The surfaces can share one endpoint and one catalog, with the surface chosen when the client connects: a query flag (`/mcp` for `search` + `execute`, `/mcp?codemode=false` for the 1:1 tool list), a header, or a field in `_meta`. Cloudflare's MCP server does exactly this across its roughly 2,500 API endpoints: the default connection costs about 1k tokens, and the flag serves one tool per endpoint (about 244k tokens, as Cloudflare reports it) for clients that implement their own code mode.

- **One catalog, two renderings.** Both surfaces read the same operation registry, scope checks and audit trail. Never fork the catalog, and never fork authorization: the OAuth audience is the endpoint, not the surface.
- **Default to the lean surface.** The 1:1 mode is an escape hatch for a host that already runs code mode itself or cannot run code, not the default.
- **The selector is connection configuration, not session state.** With the stateless core nothing is stored per session, so the flag can ride on every request or on the URL the client was configured with.
- **A proxy in front may pin the URL.** When an MCP gateway forwards to one granted URL, the client cannot append a query; the surface becomes a deployment setting, so document both URLs.
- **Document the flag in `instructions`** of both surfaces, and test both against the same catalog: same scopes, same audit, same tool results.

## Endpoint families - one principal server, optional focused ones

The other axis of splitting is by capability family, not by size: a complete principal endpoint plus focused endpoints that a client connects only when it needs them (documentation, browser automation, sandbox containers, monitoring, SaaS posture checks). Each connection pays only for the tools of its endpoint, and each family gets the risk model, scopes and release cadence it deserves.

- **One catalog, owned groups.** Every tool belongs to exactly one owner group in the catalog (no duplicate definitions or forked implementations). Choose one endpoint topology and test it explicitly:
  - *Disjoint split* (recommended past ~30 tools or ~35k tokens): each owner group maps to one endpoint URL, and tests assert endpoint tool sets are pairwise disjoint.
  - *Principal + focused subsets* (when callers want either one full connection or a scoped subset): the principal endpoint mounts all owner groups while focused endpoints mount declared subsets (or isolate high-risk families such as browser/sandbox); tests assert each focused endpoint matches its subset of the same catalog.
- **Each URL is its own OAuth resource** (RFC 8707): same issuer, distinct audience per endpoint. A token for the principal is refused by the browser endpoint. Declare scopes per endpoint, and give the one with network egress stricter limits than a read-only docs endpoint.
- **The client selects by URL**, so nothing is stored per session, and an MCP proxy that forwards to one granted URL already supports the split: the operator grants the subset.
- **Budget and measure each endpoint separately.** One endpoint's tool count never justifies another's.
- **Combine it with the surface flag**: the family decides who connects, the flag decides what surface that connection renders.

## Code Mode - `search` + `execute`

Instead of exposing every operation as its own tool, expose two:

- `search` - a read tool over the operation catalog (OpenAPI, proto, an internal registry). It returns compact signatures, not full JSON Schemas.
- `execute` - takes a short script (normally TypeScript or JavaScript), runs it in a sandbox where the only capabilities are injected, already-authenticated proxy functions, and returns the script's final value.

The model discovers only the operations it needs, chains calls, loops, filters and aggregates inside the sandbox, and puts only the clean result into context. Cloudflare popularised it as Code Mode (running the script in a Dynamic Worker V8 isolate), and Anthropic proposed the same shape in parallel as code execution with MCP. It is a server-side pattern built from ordinary tools: no protocol version defines a code-execution primitive, so it works on any spec revision and in any host that can render a tool result. The panel caveat from [§3b](SKILL.md#3b-mcp-apps-panels---an-addition-never-the-only-path) does not apply for the same reason: the sandbox runs on your server, not in the host.

Why it wins:

- **Fixed context cost.** Two tools cost about 1k tokens, however many operations sit behind them. A hundred-tool surface costs about 100k before the first action.
- **Model accuracy.** LLMs are trained on far more code than on filled-in JSON schemas; a short script with a loop usually beats five speculative tool calls.
- **Work happens off-context.** Filtering, pagination and aggregation run in the sandbox, so gigabytes of intermediate payload never enter the model's window.
- **Fewer turns.** A five-step chain is one call.

### The `search` contract

- Input: `query` (natural language or a name fragment), optional `group`, `limit`, `cursor`.
- Output per hit: `name`, a one-line `summary`, and a compact signature (`interface CustomerOps { getCustomer(id: string): Promise<Customer>; listOrders(filter: OrderFilter): Promise<Page<Order>> }`), with shared types emitted once.
- Cap the hits, paginate with a cursor, keep a deterministic order, and answer a miss with did-you-mean candidates: the model mistypes names constantly and a blind retry costs a round trip.
- Never return full input schemas or descriptions from `search`. Prose belongs in the operation's one-line summary; the signature carries the types.

### The `execute` contract

- Input: `code`, optional `timeoutMs` (the server clamps it to its own maximum), optional `description`.
- Output: the script's final value. Declare a small `outputSchema` such as `{ result: <any>, logs: string[] }`, populate `structuredContent`, and emit the JSON text copy in `content[]` (see [§3a](SKILL.md#3a-tool-output---unstructured-content-vs-structuredcontent)).
- Cap the returned bytes and the log lines. A script that prints a 40 MB page is the same failure as a chatty tool, only worse.
- A script error is a tool error (`isError: true`) with the message and the last lines of the script's stderr, so the model can repair the script. A sandbox limit hit (timeout, memory, call cap) is also a tool error, named as such.
- Annotations: `destructiveHint: true`, `openWorldHint: true`, never `readOnlyHint`, whatever most scripts do. `execute` can do anything the proxy can, and the client cannot inspect the code.
- Describe the available bindings in the tool description, or return them from `search`: the model cannot call what it cannot see.

### The sandbox

The script is untrusted input. The model wrote it, and earlier tool results may have steered it, so treat it with the same suspicion as a URL argument in [SECURITY.md](SECURITY.md#b-ssrf-in-url-taking-tools).

- **No ambient anything.** No network, no filesystem, no environment variables, no child processes. The only capability is the injected binding.
- **Hard limits.** Wall time, CPU, memory, output bytes and proxied calls per execution. Enforced by the parent process, not only by the runtime's flags.
- **Fresh instance per call.** Nothing survives into the next execution; cross-call state uses the explicit-handle pattern ([TRANSPORT.md](TRANSPORT.md#8-request-model---the-stateless-core)).
- **No credentials in the sandbox.** The binding is a proxy to your backend that enforces RBAC and scopes and audits every call. The script never sees a token, and cannot ask for more scope than the caller already had.
- **Attribute everything.** Log the script source, the correlation ID, and every proxied call with its arguments summary. A code-execution tool without an audit trail is a blind spot.
- **The proxy decides, not the script.** Content the script reads from one call may carry injected instructions for the next. The proxy checks each call against the caller's scopes regardless of what the script believes it is doing.

### Runtime options

| Runtime | Script language | Isolation | Notes |
|---|---|---|---|
| Deno | TS/JS | Separate process, permissions denied unless granted | Simplest to ship: grant nothing, cap memory, let the parent enforce the timeout |
| QuickJS / WASM | JS | In-process WASM | Tiny and deterministic; you write the host bridge for bindings |
| `isolated-vm` | JS | V8 isolate | Node.js; per-isolate memory limit |
| Starlark | Starlark (Python-like) | In-process, no I/O unless injected | Deterministic and small, idiomatic for a Go server; no JS ecosystem |
| Yaegi | Go | In-process Go interpreter | Restrict imports; slow; not a security boundary by itself |
| Ephemeral container | Anything | The strongest boundary | Slowest start; needs a container runtime on the server |

In-process interpreters (Starlark, Yaegi, plain QuickJS) are a resource-limit boundary first. Since the code is adversarial, prefer a process or VM boundary for the security one.

```sh
# No --allow-* flags: net, read, write, env and run stay denied.
# The parent sets the timeout, the cwd and the prelude that injects the bindings.
timeout 10 deno run --no-config --no-npm --no-remote --cached-only \
  --v8-flags=--max-old-space-size=64 /srv/sandbox/main.ts
```

### When to adopt it

- **Yes:** more than 15-20 operations, responses that need filtering before the model reads them, habitual multi-step chains, or a tool list already past ~20k tokens.
- **No:** three to five narrow tools, or no owner for the sandbox. The overhead is a whole execution environment with limits, logs and tests.
- **Migration:** keep the hot tools direct, add `search` and `execute` over the long tail, and measure token cost and task success before and after. Do not flip the whole surface at once.

### Testing it

- A fake proxy that records calls, and golden scripts for search, filter, chain and error.
- Adversarial scripts: `while (true) {}`, a huge allocation, a huge output, a `fetch`, a file read, an attempt to print the binding's internals. Each must fail inside the sandbox with a tool error, not crash the server.
- Assert that the timeout, the memory cap, the output cap and the call cap each fire.
- Run the suite with no network on the machine: the sandbox must not need it.
