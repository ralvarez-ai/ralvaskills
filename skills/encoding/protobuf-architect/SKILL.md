---
name: protobuf-architect
version: 1.4.0
description: Protocol Buffers (proto3) standards - Buf-style package naming, protovalidate (CEL), buf toolchain for lint/breaking/generation, field-number reservation, well-known types. Language-agnostic schema design. Use when designing or evolving .proto files.
---

# Protocol Buffers Architecture

Language-agnostic schema standards. Existing proto files target **proto3** + `buf` toolchain (with **Protobuf Editions 2023/2024** as the successor syntax; see §11). Validation uses `protovalidate` (CEL). Code generation is per-language and out of scope here - see the language architect skill for the generated-code idioms (e.g. [go-architect](../../languages/go-architect/SKILL.md) when generating for Go). File-layout, validation, codegen, and breaking-check snippets in [RECIPES.md](RECIPES.md); pinned tool versions in [STACK.md](STACK.md).

## 1. File layout & package naming

Buf-style hierarchical packages - `<org>.<product>.<resource>.<version>`. Mirrors the on-disk path. One service or coherent message group per file. Tree + package declaration in [RECIPES.md](RECIPES.md).

- **Package = directory path.** `acme/shop/users/v1/` → `package acme.shop.users.v1;`. Enforced by `buf lint`.
- **Prefer Buf Managed Mode for language package options.** With Managed Mode enabled in `buf.gen.yaml` (see [RECIPES.md](RECIPES.md)), **omit manual `option *_package` / `csharp_namespace` declarations** from `.proto` files so Managed Mode owns them consistently without silent overrides or language coupling. Only add manual `option *_package` declarations if you deliberately opt out of Managed Mode - and then keep them identical across every file in the package, set up front.
- **One `service`** definition per file; supporting messages can live alongside or in sibling files.

## 2. Message design

- **All fields are `optional` semantically in proto3.** Use the explicit `optional` keyword (proto3.15+) when "field absent" must be distinguishable from "field present with zero value" - common for PATCH-style partial updates.
- **Field names: `snake_case`.** Enforced by `buf lint`. The language plugin converts to the target idiom (Go `CamelCase`, Python `snake_case`, etc.).
- **Message names: `PascalCase` singular.** `User`, not `Users` (the collection is `repeated User`).
- **Enum names: `PascalCase`.** Enum *value* names: `UPPER_SNAKE_CASE` **prefixed with the enum name** to keep them unambiguous across imports. Example in [RECIPES.md](RECIPES.md).
- **`*_UNSPECIFIED = 0` is mandatory** - proto3 default is 0; making the zero value an explicit "unspecified" sentinel prevents accidental defaults from being mistaken for real states.
- **No primitive wrappers (`google.protobuf.StringValue` etc.) at API boundaries.** Use `optional` instead - it's the modern equivalent and doesn't require importing `wrappers.proto`.
- **Avoid `map<K, V>` when ordering or evolution matters.** `repeated KeyValue` with explicit `key`/`value` fields gives you ordering, validation, and the ability to add metadata per entry later.

## 3. Field numbering & reservation discipline

- **Field numbers 1-15 use 1 byte on the wire; 16-2047 use 2 bytes.** Reserve 1-15 for fields read on every request (IDs, status, frequently-accessed metadata).
- **Never reuse a field number.** When deleting a field, `reserved` it forever (example in [RECIPES.md](RECIPES.md)).
- **Never change a field's type.** Changing `int32 age = 5;` to `string age = 5;` is a breaking change at the wire level. Delete + reserve + introduce a new field with a new number instead.
- **`buf breaking` enforces both rules** in CI (see §8).

## 4. Versioning

- **Version is part of the package path** (`acme.shop.users.v1`), never appended to message names (`UserV1` is wrong).
- **A new major version = a new `vN` package + a new directory.** `v1/` and `v2/` coexist; clients migrate at their pace.
- **Additive changes stay in the same version.** Adding a new optional field, a new enum value, or a new service method does not break clients - no version bump needed.
- **Breaking changes always go to a new major version.** Field removal, type change, semantic change, required-field tightening.
- **Deprecate before remove.** Add `[deprecated = true]` on the field; communicate via `Deprecation` headers when wrapped in REST; remove only in the next major version after migration is complete.
- **Forward-compatible client decoding.** Clients map unrecognized enum values added by a newer server to `unknown` rather than raising on read, and fail fast with a clear error when callers pass `UNKNOWN` as a filter. When an older server may silently ignore a new additive request field, verify the echoed response field before trusting the requested behavior.
- **Multi-module tagging order.** When one contracts repo publishes base modules (shared types) alongside service modules, tag the base modules first and verify dependent module manifests require the new base tags before cutting service tags, so consumers never pull stale import paths.

## 5. Validation - `protovalidate` (CEL)

Buf's `protovalidate` is the modern, declarative replacement for the older `protoc-gen-validate` (PGV). Constraints are CEL expressions attached as field options; validation runs at runtime via per-language `protovalidate` libraries. Field-level and cross-field examples in [RECIPES.md](RECIPES.md).

- **Validate at the boundary** - server-side, in the gRPC interceptor (see [grpc-architect §4](../../protocols/grpc-architect/SKILL.md#4-interceptors---mandatory-chain)). Don't rely on clients to validate.
- **CEL allows cross-field rules** via `(buf.validate.message).cel`.
- **Skip the old `protoc-gen-validate` (PGV).** It's deprecated; protovalidate's CEL is more expressive and the runtime is maintained.

## 6. Code generation - `buf generate` + `buf.gen.yaml`

One config file at the repo root drives all generators. Versions of the plugins are pinned in `buf.gen.yaml` itself (never `:latest`); no `protoc` invocation by hand. Full config in [RECIPES.md](RECIPES.md).

- **Generated code is committed** in monorepos and in any repo whose consumers don't run `buf` themselves. Commit it under `gen/<lang>/...` clearly separated from hand-written source.
- **Generated code is never edited** by hand. If you need to add helpers, write them in sibling hand-written files.

## 7. Linting - `buf lint`

`buf lint` runs the `STANDARD` rule set out of the box (proto3 conventions, naming, file structure). Add to CI. `buf.yaml` config in [RECIPES.md](RECIPES.md).

Common lint catches:

- File package doesn't match directory path
- Field name isn't `snake_case`
- Enum value not prefixed with enum name
- Missing `*_UNSPECIFIED = 0`
- Inconsistent per-language `option *_package` across files in the same package (e.g. `PACKAGE_SAME_GO_PACKAGE` - `STANDARD` checks intra-package consistency, not presence)

## 8. Breaking-change detection - `buf breaking` in CI

`buf breaking --against '.git#branch=main,subdir=proto'` blocks merges that introduce breaking changes without an intentional new `vN` package. Buf's breaking categories run from **strictest to loosest**: `FILE` (default - per-file generated-source compatibility; prevents moving declarations across files) > `PACKAGE` (per-package source compatibility; allows moving declarations between files in the same package) > `WIRE_JSON` (binary wire + JSON compatibility) > `WIRE` (loosest - binary wire compatibility only; allows JSON-breaking renames). Keep `FILE` unless you have a reason to accept a looser contract.

- **Run on every PR.**
- **The check compares against the main branch state.** Workflows that want to compare against a tagged release can pass `--against '.git#tag=v1.5.0,subdir=proto'`.

## 9. Well-known types

Use the Google-provided well-known types instead of inventing equivalents.

Table of types by use case (Timestamp, Duration, Date, Money, Struct, Empty, optional, FieldMask): [RECIPES.md](RECIPES.md#well-known-types).

- **Always import via the canonical path.** Don't copy these into your own packages.
- **`Timestamp` over `int64 unix_ts`** for any human-relevant time. Wire size is similar; human readability wins.
- **`Struct` is a hint of bad design.** Schemaless data in a typed schema is a smell - model it relationally if you can. Same opinion as [sql-architect §10](../../databases/sql-architect/SKILL.md) on JSONB.

## 10. Common types / shared messages

When two services need the same domain concept (`Money`, `Address`, `CustomerId`), put it in a shared `types/v1/` sub-package - example layout in [RECIPES.md](RECIPES.md).

- **`types/v1/`** is its own versioned package. It evolves on the same major-version contract as anything else.
- **Avoid premature sharing.** Two services with similar-looking `Address` messages might genuinely have different semantics; force the sharing only when the model is provably the same.
- **Never put services in the shared package.** Only messages.

## 11. Protobuf Editions (2023/2024)

Editions unify `proto2` and `proto3` behind explicit file/field feature flags so future defaults evolve without splitting the language.

- **`edition = "2024";`** replaces `syntax = "proto3";` for new schemas once all target generators and runtimes support Edition 2024.
- **`enforce_naming_style`:** Edition 2024 defaults to `STYLE2024` (strict naming enforcement compatible with `buf lint` conventions; override to `STYLE_LEGACY` only when migrating legacy files).
- **`default_symbol_visibility`:** Edition 2024 defaults to `EXPORT_TOP_LEVEL`; set `option features.default_symbol_visibility = LOCAL_ALL;` on internal files to keep helper messages private by default.
- **`export` / `local` keywords:** annotate individual top-level messages or enums (`export message User`, `local message InternalState`) to declare public API surface explicitly without separate internal packages.
- **Migration path from `proto3`:** migrate to `edition = "2023";` first (preserving exact `proto3` wire and presence defaults via explicit feature settings or the edition migrator), run `buf breaking` and `buf lint` to verify zero wire/API drift, then step to `edition = "2024";` adopting `export`/`local` and `enforce_naming_style` deliberately.
