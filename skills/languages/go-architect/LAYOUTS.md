# Repo layouts for Go projects

There is no single correct layout - only better fits for a project's shape. This file is a
catalogue to **review per project** and to revisit when the project changes. [SKILL.md](SKILL.md)
§10, §16 and §17 hold the rules; this file holds the options, trade-offs and a review checklist.

## How to use this file

1. Fill in the review checklist at the bottom for the project.
2. Pick the **lightest** layout that fits. Move down the list only when a concrete pain appears
   (god package, import cycle, a context that must be extracted, a team boundary).
3. Record the choice and its reason in the repo (an ADR or the repo's `AGENTS.md`).
4. Re-review when contexts, binaries or teams change.

## Package & workspace rules (from SKILL.md §10, §16, §17)

### Package naming, boundaries & generated code (§10)

- **Naming:** Short, lowercase, single-word, and named for what it *provides*, not what it contains. `util`, `common`, `helpers`, `shared`, `types`, `model` and `core` are catch-alls: [Go's package-name guidance](https://go.dev/blog/package-names) and the Google style guide call them uninformative, and the name becomes a permanent prefix at every call site (`jwt.Sign`, not `util.Sign`). A helper used once stays unexported next to its caller; promote it only when a second package needs it, and split a growing bucket by concept.
- **Cross-context vocabulary (single-module repo):** when several contexts genuinely share value types or pure rules, give them one top-level package named for the vocabulary it provides - `money` (`money.Currency`), `permission` (`permission.EntryRead`), or the domain word itself (`finance.Money`, `finance.Action`). DDD's `kernel`/`domain` are acceptable but generic; `shared`/`common` are not. Prefer the focused name when the domain word is already a context. Keep it to value objects and pure functions - no DB, no identity, no behaviour one context would want to change alone - and split it when it holds unrelated clusters. `pkg/` stays vocabulary-free and technology-shaped, and exists only when an external module imports it - otherwise the code is `internal/`; do not mix the two.
- **No `port/`, `adapter/`, or `adapters/` folders.** The interfaces a context declares belong in its root package (`ledger/sale` declares `Sales` in `inbound.go` and `Repository` in `port.go`), where implementations already import the domain types. A separate port package survives only when a cycle or cross-context contract forces it, and then it is named for the contract (`coreapi`, not `port`). Same rule rejects `adapter/` and `adapters/`: name every implementation package for what it adapts (`postgres/`, `artifactstore`, `jobstore`, `workerio`, `client/<protocol>/`, `<protocol>/`).
- **Directory = package.** Splitting a package to hit a file count changes the import path, package name, and exported surface - split on a real seam, not on size. Many well-named files in one package is normal (`net/http`, `go/types`); navigability, not count, is the trigger. See [code-design-refactor §4](../../refactoring/code-design-refactor/SKILL.md#4-extract).
- **Generated contract code lives in `gen/` beside its consumer.** Split mixed packages: hand-written code stays in the parent (`internal/api/client/`), generated code moves to `gen/` (`internal/api/gen/client/`). `gen/` is the directory name, not the package name (`apigen`, `wire`, `schemas`). Generated packages are leaves: hand-written code imports them, never the reverse.

### Multi-module workspaces (`go.work`, §16)

For repos where `go.work` ties together independently-versioned modules - one per bounded context, plus shared libraries - rather than a single `go.mod`.

- **Module boundary is the real privacy/reuse unit.** Once something is its own module (own `go.mod`), nesting it under `internal/` adds nothing extra - Go's `internal/` restriction is single-module-tree enforcement. Treat directory placement under `internal/` as organizational labeling only; if a service module needs an internal-only boundary inside itself, nest `internal/` *inside* that module (e.g. `services/order/internal/wire/` or `internal/order/internal/wire/`).
- **`pkg/*`:** each subdirectory its own module, only for code genuinely shared by 2+ service modules (validation, observability, RFC 9457 problem mapper). Don't create `pkg/` speculatively.
- **Root-level `domain`:** only for value objects/types genuinely shared *across* bounded contexts (deliberate Shared Kernel per [ddd-architect](../../design/ddd-architect/PATTERNS.md#1-context-mapping-patterns)).
- **One bounded context = one service module** (e.g. `services/<service>` or `internal/<service>` when using `internal/` for organizational grouping). Never add an `adapters/` bucket: place implementations as sibling packages named by role and protocol (`postgres/`, `client/<protocol>/`, inbound `<protocol>/` such as `rest/`, `grpc/`, `mcp/`). For domain-heavy modules, pair `domain/` and `usecase/` with those sibling packages; keep the composition root in `bootstrap/` (or `internal/wire/`) inside the service module, not a root `app/` bucket. "Service" here means the deployable module, not DDD's Domain/Application Service (which live inside `usecase/`).
- **`cmd/<service>` vs the service module:** keep them distinct. `cmd/<service>/main.go` stays minimal (flags/env, `signal.NotifyContext`, call into the service module, exit code); the service module owns the composition root (DI graph, adapter wiring, server lifecycle).
- **Cross-context calls** never reach into another context's `domain/` or sibling implementation packages (`postgres/`, `client/<proto>/`, `<proto>/`). They go through its public API (HTTP/gRPC), and the calling context defines its own ports (`OrderCreator`, not `order.Repository`).
- **`use` paths are relative** (`use ./services/order`), never absolute machine paths.
- **Never an empty `go.work` or a single `use .`** - delete it and keep the module's own `go.mod`.
- **A module is a bounded context, a client, or a contract - never a package or a binary.**
- **Never vendor a first-party sibling repo under `third-party/`.** Depend on it as a module (`use` locally, versioned `require` otherwise).
- **No hyphens in new module paths or in any `cmd/<name>` directory.** Lowercase letters and digits (`cmd/registrygen`, not `cmd/generate-registry`); existing hyphenated module paths are grandfathered. Check: [`assets/check-no-dash-names.sh`](assets/check-no-dash-names.sh) (`--modules` for new modules).
- **Worked example:** order + checkout workspace in [RECIPES.md](RECIPES.md).

## Selector

| Project shape | Layout |
|---|---|
| Library or SDK | 1. Library |
| One binary, few concepts, CRUD-ish | 2. Flat by concept |
| Several features, one team, one deployable | 3. Feature-first |
| Domain-rich features, real ports, 2+ adapters | 4. Feature-first, escalated |
| Many contexts in one repo | 5. Grouped at the root |
| Several deployables, separate teams or release cadence | 6. Multi-module workspace (§16) |
| Tightly entangled contexts, one team, one binary | 7. Layer-first |

Module count, process types, generated code, tests and ownership are orthogonal to this choice - see the sections after the layouts.

## Layouts

### 1. Library
Root package is the public API; `internal/` for everything else; no layer folders. Examples,
`cmd/` helpers and generated code live beside, never inside, the API package.

### 2. Flat by concept
```
cmd/<binary>/main.go
internal/<concept>/      one package per concept, file-prefixed inside
pkg/                     only if something is genuinely reusable outside the repo
```
Cost: none until a package becomes a god package; that is the signal to move to 3.

### 3. Feature-first
```
<feature>/
    *.go        model + rules + use cases + the interfaces it consumes, flat, concept-named
    <impl>/     implementations named by technology or variant (postgres, nats, docker)
    internal/   private helpers
cmd/<binary>/   main.go only
internal/<binary>/   composition root (avoids overloading `app`)
```
Interfaces are declared next to the consumer; fakes live in `fake/`, `testing/` or `_test.go`.
Cost: model and use cases share a package, so purity is by convention and by test, not by compiler.

### 4. Feature-first, escalated
```
<feature>/
    core/                 model, rules, ports the rules declare - no framework imports
    <use-case layer>/     operations | usecase | application - named for what it holds
    <tech>/               sibling role/protocol packages (postgres/, client/<proto>/, <proto>/)
```
Use for domain-heavy features only (real invariants, 2+ adapters per port, a model that must be
compile-time-isolated). Skip any layer a feature does not need. Avoid stutter (`order/core/core`).

### 5. Grouped at the root
```
platform/<ctx>/     group named for the area, not a generic `contexts/`
billing/<ctx>/
pkg/  contracts/  cmd/  internal/
```
Introduce groups past ~7 contexts so the root stays at a handful of folders; cap groups at ~5-7.
Keep reserved names (`pkg`, `contracts`, `cmd`, `internal`) distinct from group names. With
fewer contexts, put them straight at the root. `**/` path patterns make the rank rule
indifferent to grouping.

### 6. Multi-module workspace
`go.work` with one module per context or per group; heavy or shared adapters can be their own
module (`<ctx>-<tech>`) so `go.mod` - not a test - forbids the import. Extract a group once it
passes ~8-10 contexts or gets its own team. See SKILL.md §16.

### 7. Layer-first (discouraged / legacy exception)
```
core/<ctx>/  services/<ctx>/  adapters/<ctx>/  contracts/  pkg/  cmd/  internal/
```
Cuts against SKILL.md §10's no-layer-bucket and no-`adapters/` rules: keep only for tightly interdependent legacy contexts owned by one team in a single binary. Trades context extractability for a single trivial rank rule; a context lives in three trees and cannot be lifted out as a module or deployable, and shared layers attract catch-all packages. If contexts are not really separate units, redraw the contexts before choosing this.

## Module count and versioning

One `go.mod` is the default. Add modules only for a concrete reason:

| Reason to split | Cost to weigh |
|---|---|
| Independent release cadence or semver (a published library inside a service repo) | Tag per module (`<path>/v1.2.0`), `replace` directives for local dev, changelogs per module |
| Different dependency sets that must not leak (a heavy adapter, a CLI vs a server) | More `go.mod`/`go.sum` to keep in step; Renovate/Dependabot noise |
| Team boundary where `go.mod` should forbid imports | CI must build and test each module; tooling that assumes one module (some linters, coverage) needs `go.work` or loops |
| Extractable context or group | Cross-module refactors become multi-step |

A single module with many `cmd/*` binaries and an enforced rank rule covers most repos. Do not split only because the tree is big, and never one module per package or per `cmd/` binary: a module is a bounded context, a client or a contract, and every split multiplies `go.mod`/`go.sum`, tags and CI. Major-version directories (`v2/`) and versioned `api/` packages belong to libraries and wire contracts, not to internal layout.

## Process types

The layouts above describe the model. The process shape on top differs:

- **HTTP/gRPC API:** `cmd/<api>/main.go` parses flags and env, `internal/<api>` wires the graph and server lifecycle, transports sit beside the use cases (`<feature>/http`, `<feature>/grpc`) or in `<feature>/<transport>/`.
- **CLI:** `cmd/<cli>/main.go` calls `internal/cli`; one file per subcommand; commands call feature APIs and never hold business rules.
- **Worker / consumer:** handlers per message type live in the feature (`<feature>/consumer`), the subscription and retry wiring lives in the composition root. Keep the outbox and idempotency logic with the feature that owns the event.
- **Several processes, one codebase:** one `cmd/<binary>` and one `internal/<binary>` each; features are shared, wiring is not.

## Generated code and SQL

- **Where:** a `gen/` directory beside the hand-written package that consumes the contract. Split server and client types when both exist: `internal/api/gen/server/` (OpenAPI handler types), `internal/api/gen/client/` (wire types), with the hand-written client in `internal/api/client/`. Other shapes: `gym/rest/handler/gen/`, `internal/controlplane/api/gen/`, `internal/mcpserver/gen/` (`internal/mcpserver/schemas/` stays hand-written).
- **Mixed packages must be split.** A directory holding `client.go` plus `types.gen.go` is the anti-pattern: move `types.gen.go` to `gen/`, keep the hand-written client in the parent, and compile after the split. A package that is mostly generated still keeps its hand-written tests and docs in the parent; only the generated files move.
- **Standalone contracts:** when a contract is its own module consumed by other repos, `contracts/<name>/gen` is fine. Inside an app, generated output goes beside its consumer, not at the module root.
- **SQLC stays with its context under `gen/`.** `<ctx>/postgres/gen` holds sqlc output beside its queries so all generated code (OpenAPI, protobuf, JSON Schema, sqlc) follows one `**/gen/**` convention. Name the Go package `db` (or `sqlcgen`), not `gen`. Repos already using `<ctx>/postgres/db` may keep it until migrated.

```text
internal/api/
├── client/              # hand-written HTTP client
└── gen/
    ├── server/          # generated OpenAPI server types
    └── client/          # generated client wire types
```

- **Committed or not:** commit generated code when consumers must build without the generator; otherwise generate in CI. Pick one rule per repo and write it down.
- **Tooling:** exclude generated paths from the rank test, linters and coverage by pattern (`**/gen/**`, `*.pb.go`, `*.sql.go`), and mark files `// Code generated ... DO NOT EDIT.`
- **Guard the location, not just the header.** A script fails when `*.gen.go`, `*.pb.go`, `*.sql.go`, `*.gen.ts` or `schema.d.ts` appears outside `**/gen/**` (allowlist tool scaffolding: `web/src/routeTree.gen.ts`, `web/src/vite-env.d.ts`, `telemetry/*.pb.go`, and `**/postgres/db/` only for repos not yet moved to `gen/`). It catches the file that drifts back beside hand-written code and the generated output that scatters again.
- **Migrations:** per-service next to the schema owner, one numbered sequence per database, not per feature.

## Cross-context communication

- **Integration events and shared contract types** live in the publishing context's contract package (or `contracts/` when wire-only). Consumers depend on the contract, never on the publisher's model.
- **Shared vocabulary stays tiny and deliberate:** value objects and pure rules only, no behaviour that one context would want to change alone. Name it for what it provides (`finance`, `money`, `permission`), not a catch-all (`shared`, `common`, `types`); DDD's `kernel`/`domain` are acceptable but generic. Prefer the focused name when the domain word is already a context, split it when it holds unrelated clusters, and keep vocabulary-free helpers in `internal/` unless an external module imports them (then `pkg/`).
- **Port signatures are part of the boundary.** An interface or func type may use the shared vocabulary, `pkg` and the standard library, never a sibling context's exported type - even when the import itself is allowlisted. Put the shared type in the vocabulary package or declare a consumer-local interface. Enforce it with an AST test over the context root; the import-level rank test cannot see this leak.
- **Cross-repo sharing is a library, not a copied package.** When the same vocabulary is needed by independently versioned modules, publish it as a small library (`corekit`-style error kinds, a contracts module) and let each app compose it; do not fork a `kernel` into every repo. Never vendor a first-party sibling repo under `third-party/` - depend on it as a module (workspace `use` locally, versioned `require` otherwise); a copied tree hides the real dependency and forks the code. Inside one module, a `domain/<concept>/` tree is the same idea split by concept - keep each subpackage small and named for its concept.
- **Rule:** a context never imports another context's `core/`, feature root or adapters. If two contexts need the same type, either the shared vocabulary owns it or each defines its own and a translator sits at the boundary.

## Adapter names: role and protocol

Every context root holds the same few adapter shapes; name them by role and protocol, one axis per
level:

```
<ctx>/
  entity.go port.go service.go
  postgres/            the store (sqlc + pgx under gen/)
  client/<protocol>/   outbound: client/rest, client/grpc
  <protocol>/          inbound handlers: mcp/, rest/, grpc/
```

- **Role folder plus protocol leaf for outbound; protocol only for inbound.** `client/rest` reads as
  "the REST client"; `mcp/` is the handler package the shared MCP server registers. Do not add
  `remote/` (a second word for `client/`), `transport/` (it implies a server the package does not
  own), or `handler/` (Kubernetes' `endpoints/handlers` is a subpackage of its API server, not one
  per resource).
- **Servers stay at the application level.** `internal/api` (HTTP), `internal/grpcserver` and
  `internal/<mcp>` own the listeners, auth, error mapping and lifecycle; the context packages are
  handlers. When a context owns inbound handlers, `<ctx>/mcp` - later `<ctx>/rest`, `<ctx>/grpc` -
  is the whole name.
- **`rpc` names an RPC layer you own; stock gRPC is `grpc`.** etcd `v3rpc`, CockroachDB `pkg/rpc`
  and Consul `agent/rpc` are in-house RPC/endpoint surfaces; a generated gRPC client is
  `client/grpc` (OpenTelemetry's `otlptracegrpc` uses the same word).
- **Generated code keeps the role on the type** (`XClient`/`XServer`); the package keeps the domain
  or the protocol.
- **Single-context apps keep `transport/<protocol>`** as the app-level server layer (Consul
  `agent`, Vault `http`, several small apps that follow this skill). The per-context split above is
  for multi-context modules where each context has its own surfaces.
- **`pkg/` only when an external module imports it.** Otherwise the code is `internal/`: Go gives
  `pkg` no meaning, and a repo that calls its own `pkg/` "not a public promise" should not keep the
  folder.

Evidence: etcd `server/etcdserver/api/{v3rpc,etcdhttp}`, Vault `http/`, Consul `agent/` with
`agent/rpc`, Nomad `command/agent`, Prometheus `web/api/v1`, Grafana `pkg/api`, Kubernetes
`client-go` (a published client) next to `apiserver` (the server) and `cri/{remote,server}` (role
folders). Clients are separate modules (`client-go`, `clientv3`, `consul/api`) or a `client/`
folder; servers are not published.

## Test layout

- Unit tests sit beside the code (`_test.go`); `testdata/` beside the package that reads it.
- Integration and end-to-end tests that need Docker or a network live in the package they exercise behind a build tag (`//go:build integration`), or in `<feature>/integration` when they span implementations.
- Shared helpers go in `internal/testutil` (or a `<feature>/fake` package when they are specific), never in `pkg/`. A library's public test doubles are a `<pkg>test` package beside what they fake (`identitytest`, `notifiertest`, `storetest`).
- The architecture test lives in one place (`internal/archtest`), may import anything to inspect it, and is itself exempt from the rank rule. Test code may import across layers; production code may not.

## Ownership and CI scoping

Layout follows team boundaries. Align top-level directories with `CODEOWNERS` entries and with path-filtered CI jobs, so a change to one group runs one group's checks. If a directory has no single owner, it is usually either a shared library that needs one, or two contexts that were never separate.

## Non-Go parts of the repo

- **Polyglot monorepo:** keep the Go module in one place with `go.mod` (or `go.work`) at its root, so Go tooling and module paths are unambiguous. The repo root (shape A) and a `backend/` subtree (shape B) both do - see *App repo with a SPA* below.
- **Ops and tooling:** `deploy/`, `scripts/`, `tools/` (build-time Go tools, pinned via `tools.go` or the `tool` directive), `docs/`. Keep them out of `cmd/` and `internal/`.
- **The root** holds `go.mod`/`go.work`, the task runner file, `mise.toml`, `README`, `AGENTS.md`, `opencode.json`, `.mcp.json`, CI config and `CODEOWNERS` - little else.

### App repo with a SPA - two shapes

Most app repos pair a Go module with a JavaScript/TypeScript single-page app. Two shapes fit that;
neither is universal, and the ecosystem does not settle it: of ~30 active Go repos with a SPA
checked, roughly nine in ten put the module at the repo root, and the rest use a `backend/`-style
subtree. Pick per repo from the signals below and **write the choice down** (an ADR or the repo's
`AGENTS.md`).

#### Shape A - the module at the repo root

```
repo/
├── go.mod  go.sum  sqlc.yaml  .air.toml  .golangci.yml
├── Dockerfile[.worker|.mcp]
├── cmd/<binary>/            main.go only: flags/env, then internal/<binary>
├── internal/<binary>/       composition root per binary, plus private helpers
├── internal/webui/          //go:embed all:dist + the SPA handler
├── <ctx>/                   bounded contexts, flat; postgres/, client/<proto>/, <proto>/ as siblings
├── kernel/  pkg/  db/
├── contracts/{openapi,proto,schema}/
├── web/                     the SPA; its build is copied into internal/webui/dist
├── config/  bin/  scripts/  docs/  deploy/
└── AGENTS.md  README.md  CHANGELOG.md  Taskfile.yml  mise.toml
```

Reads as: the repo *is* the Go project and the web UI is one of its faces. `go build ./...`,
`go test ./...` and `go list ./...` cover everything that matters, the module path is the repo
path, and no segment exists only to separate toolchains.

Choose it when the Go binary is the product (API, CLI, worker, MCP server), one team owns the
repo, and the SPA is a compiled asset the binary serves. Costs: a browser-facing directory (`web/`)
sits beside `cmd/` and `internal/`; a large repo needs its contexts grouped (layout 5) so the root
stays readable.

#### Shape B - `backend/` with a sibling `frontend/`

```
repo/
├── backend/                 the Go module: go.mod lives here
│   ├── cmd/  internal/  <ctx>/  kernel/  pkg/  db/
│   └── go.mod  go.sum  sqlc.yaml
├── frontend/                the SPA, its own toolchain
├── contracts/  config/  bin/  scripts/  docs/  deploy/
└── AGENTS.md  README.md  CHANGELOG.md  Taskfile.yml  mise.toml
```

Reads as: two toolchains side by side, each with its own root. Choose it when the frontend is the
primary product or another team owns it, when the root already holds several non-Go trees
(`contracts/`, mobile, infra) and the Go side should not add to the top level, or when the Go code
is a service consumed from outside the repo and the subtree name is part of its vocabulary.

Costs: every Go path carries `backend/` (imports, CI working directories, Docker `COPY`, ignore
files, docs), the module path must include it, and a reader crosses one more level. Rename the
pair, never one half.

#### Choose between them

| Question | Shape A | Shape B |
|---|---|---|
| Module path | `github.com/<owner>/<repo>` | `github.com/<owner>/<repo>/backend` |
| SPA directory | `web/` | `frontend/` |
| Embed route | `web/dist → internal/webui/dist` | `frontend/dist → backend/internal/static/dist` |
| `go build ./...` covers | everything | the module only (plus a `go.work` if other modules exist) |
| Reads as | a Go project with a UI | two projects in one repo |
| Ecosystem | the majority of flagship Go+SPA repos | monorepos where the SPA is the product |

Moving from one to the other is a mechanical window (module root, module path, ignore files, CI,
Docker, docs) and changes no behaviour.

#### Rules that hold in both shapes

1. **One module, rooted at the directory that holds only Go.** Shape A: the repo root. Shape B:
   `backend/`. Add a second module only for one of the reasons in *Module count and versioning*; a
   big tree is not one.
2. **`go.work` only for real second modules, never for a single entry.** A workspace whose only
   line is `use .` (or `use ./backend`) is friction: it changes how versions resolve, can hide a
   missing `go.sum` entry, and buys nothing. Delete it and keep the module's own `go.mod`. Every
   `use` path is relative to the workspace root; a machine-specific absolute path breaks every
   other checkout and CI, so never commit one. A
   `go.work.sum` is meaningful only next to a `go.work`; without one, remove it. `go.work` is local
   by default - gitignore it. A workspace monorepo may commit it when CI builds the workspace as one
   unit; record that choice in the repo.
3. **The module path names the directory that holds `go.mod`**
   (`github.com/<owner>/<repo>` in shape A, `github.com/<owner>/<repo>/backend` in shape B, never a
   bare `myapp`). A path that points above its own `go.mod` makes `go install`/`go get` resolve to
   a directory with no module, and every import path lies about where the file is.
4. **Each binary owns a composition root; `main.go` holds wiring only.** The root is named for the
   binary (`internal/<binary>`) or for what it is (`internal/bootstrap`, `internal/api`). With one
   binary a shared root is enough; with two or more, give each its own so one lifecycle cannot
   disturb another.
5. **Contexts stay flat** at the module root, implementations as sibling subpackages named by role
   and protocol (`postgres/`, `client/<protocol>/`, and `<protocol>/` for inbound handlers - see
   [Adapter names](#adapter-names-role-and-protocol)). Group under `ledger/`, `billing/` only past
   ~7 contexts - see layout 5.
6. **Operational directories exist once, at the repo root:** `config/`, `bin/`, `scripts/`, `docs/`,
   `deploy/`. A `backend/scripts/` next to a root `scripts/` is two homes for one concern, and
   `backend/config/` splits configuration by language instead of by scope.
7. **Contracts are the source of truth; generated code lives inside the module; embedded assets
   live under `internal/`.** Do not mirror `contracts/openapi/` as a second `openapi/` at the module
   root: put the merged artefact and its `embed.go` in `internal/<name>/` so the two are not
   mistaken for each other.
8. **The frontend build reaches the binary one of two ways - pick one and record it.** `//go:embed`
   cannot escape its package directory, so the SPA has two valid routes:
   - **Copy:** `cp -r web/dist internal/webui/dist` in the task runner, CI and the Dockerfile.
     Simple, but the step lives in three places that must stay in step.
   - **Frontend-local module:** a `go.mod` + `embed.go` inside `web/` embedding `all:dist`. No copy
     step, and the extra module keeps `go build ./...` from walking `node_modules` (Go skips
     `.`/`_`/`testdata`, not `node_modules`).

   Either is fine; write the choice down and do not mix them. Never embed a mutable build directory
   from the module root, and never let the Go module reach into the SPA's sources.
9. **Name the binaries for the process**, not for the repo: `server`, `api`, `worker`, `mcp`,
   `<tool>`. A CLI called `app` beside a server called `app-server` costs a paragraph in every doc;
   `server` + `finance` + `mcp` needs none. Task namespaces (`bench:*`, `sync:*`) may name the
   runs; the executable takes the process name.
10. **Keep the directories that must exist.** `//go:embed` fails at compile time on a missing
    directory, and Docker creates a root-owned bind mount from one, so track the directory and
    ignore its contents: `internal/webui/dist/.gitkeep`, `data/.gitkeep`, `jobs/.gitkeep`,
    `backups/.gitkeep`.
11. **An adapter never imports another adapter's SDK.** A REST client used by a CLI or a worker must
    not depend on the MCP SDK (or any other transport's) for a helper: the caller owns token
    resolution and passes it in. Otherwise every binary in the repo links every transport.

#### Naming the frontend directory

`web/` is the default in this ecosystem: across 42 active Go repo roots checked in 2026-12, `web/`
appears 14 times, `site/` 6, `ui/` and `frontend/` once each. Pick by the rule that makes the tree
read as one thing:

| Directory | Reads as | Use when |
|---|---|---|
| `frontend/` | the other toolchain | the Go module is under `backend/` - the pair is the point |
| `web/` | the web face of the product | the module is at the repo root and the SPA is a compiled asset |
| `ui/` | the UI of this tool | the SPA is embedded with `//go:embed` (desktop-ish or single-binary tools) |
| `site/` `console/` `portal/` `dashboard/` | a product surface with its own name | the product has several, or the name is part of the vocabulary |
| `web_src/` | sources only, build at the root | the build system must own the root (no `package.json` inside) |

An app repo may carry two frontends: `web/` for the SPA the binary serves and `site/` for a
separately deployed landing page (five app repos here do). Keep them distinct; never merge a landing
page into the embedded SPA.

`frontend/` without a `backend/` reads as a leftover; `backend/` + `web/` reads as a rename in
progress. Keep the pair consistent, and rename the *pair*, not one half.

## Smells that mean the layout needs review

- Packages named `utils`, `common`, `helpers`, `models`, `types`, `shared`.
- One global `domain/` or `models/` holding every context.
- `pkg/` used as a dumping ground for anything "reusable" with a single consumer.
- Directories nested deeper than about 3-4 levels, or one package per type.
- A package with hundreds of files and no internal structure (god package), or two packages that always change together.
- Import cycles worked around with interfaces in a third package instead of moving the code.
- Rank-rule exceptions that only grow.
- A root-level layer bucket (`app/`, `application/`, `services/`, `core/`, `domain/`, `shared/`) whose name
  could hold anything; `app` or any layer name meaning two different things in two places.

## Cross-cutting rules (all layouts)

- **Enforce direction with a test.** Rank the layers (`pkg`/`contracts` < feature root or `core`
  < use-case layer < implementations < `internal/<binary>` < `cmd`); each may import
  its own rank or lower. Use `**/` patterns, add an import-level check where a package mixes
  layers, and record exceptions in the test so they stay visible and shrink. Across contexts,
  import only another context's public API or contract package.
- **No infrastructure in the model.** Clients, workers, queue consumers and SQL do not live in
  `domain/`, `core/` or a feature root.
- **Wire schemas get their own home** (`contracts/`), apart from `pkg/` libraries and any domain.
- **Define "context" tightly.** A real consistency boundary with its own model and language, not
  one folder per noun. Merge tiny ones into a neighbour.
- **Name the composition root for what it is** (`internal/<binary>`, `bootstrap`), not `app`,
  when `app` already means a layer elsewhere.
- **No layer bucket at the root of a multi-context module.** `internal/app/`, `internal/application/`,
  `internal/services/`, `internal/core/` and `internal/domain/` name a category, not the work: every package
  inside ends one level deeper for no gain, and the folder becomes where unrelated things land. Name each
  package for what it does (`internal/obligations`, `internal/filesync`) and let `internal/` be the privacy
  boundary. A layer folder is meaningful *inside* a feature (`<feature>/core`, `<feature>/usecase`) because it
  groups that feature's own pieces - the rule is about the root bucket across contexts. If a bucket is
  unavoidable, its children must be domains (`pkg/services/alerting`, as Grafana does), never "misc".

## What large Go codebases tend to do

Component- or subsystem-first with flat, concept-named packages - not a fixed per-context layer
triplet. The component root holds model, logic and interfaces; implementations are sibling
subpackages by variant; subpackages are split by concern only when self-contained; big packages
are organized by file prefix before folders; `internal/` holds unstable helpers; shared types or
APIs get their own package or module; `cmd/<binary>` stays thin; import direction is checked
mechanically (import-restriction files, `depguard`, custom `go list` tests). None of them introduces an
`application/` or `app/` layer at the root: Grafana groups application services under `pkg/services/<domain>`,
Gitea uses `services/`, and Argo CD (controller/server/reposerver), Prometheus, Vault, etcd, Tailscale and Moby
name the domain or the role instead. Staying flat forever
ends in a god package - that is the signal to extract a concern or escalate the feature, not a
reason to adopt layers up front.

## Migrating an existing tree

1. Record the rank rule in the architecture test first, with no files moved.
2. Extract wire contracts and generic libraries (`contracts/`, `pkg/`).
3. Rename layers mechanically (one stage, one guard).
4. Split domain from adapters context by context, last, each behind its own guard test, and
   outside windows where other sessions are editing the same files.
5. Normalize the module boundary last: module root, module path, and the operational directories
   (`config/`, `bin/`, `scripts/`) at the repo root. It touches CI, Docker files and every doc, so
   do it in one window with no functional change, and land no other refactor in it.

## Per-project review checklist

- [ ] How many binaries / deployables? Separate release cadence or teams?
- [ ] How many real contexts (own model and language)? Which are entangled?
- [ ] Which features have real ports with 2+ adapters?
- [ ] Is there a god package or an import cycle today? Where?
- [ ] Does anything need to be extracted as a module or service soon?
- [ ] Is the dependency direction enforced by a test, or only by convention?
- [ ] Which layout above is the lightest that fits? What pain would trigger moving down?
- [ ] Does each module split have a concrete reason (release, deps, team, extraction)?
- [ ] Which process types exist (API, CLI, worker), and is wiring per binary?
- [ ] Where do generated code, SQL and migrations live, and are they committed?
- [ ] Is the module rooted at the subtree that holds only Go, and does the module path name that
      directory?
- [ ] Does each binary have a wiring-only `main.go` and its own composition root (`internal/<binary>` or a named one)?
- [ ] Do `config/`, `bin/`, `scripts/`, `docs/` and `deploy/` exist once, at the repo root?
- [ ] Does the frontend build reach the binary by the documented route (copy into the embed dir, or a frontend-local module)?
- [ ] Does any adapter import another transport's SDK?
- [ ] How do contexts communicate; where do integration events and contracts live?
- [ ] Are directories aligned with `CODEOWNERS` and path-filtered CI?
- [ ] Which smells above are present today?
- [ ] Where is the decision recorded, and when is it re-reviewed?
