---
name: api-contract-reviewer
version: 1.4.0
description: Reviews REST + gRPC contracts for stability, versioning, completeness, backwards compatibility. References rest-api-architect / protobuf-architect / grpc-architect for rules; runs `buf breaking` / `oasdiff breaking`. Severity-keyed findings. Use when reviewing a new endpoint, proto change, or before a breaking-change release.
---

# API Contract Reviewer

Reviews **contracts** - REST OpenAPI specs and protobuf `.proto` files - for stability, versioning hygiene, and completeness. Catches the contract issues architects encoded rules against before they ship to clients.

## 1. When to invoke

- A PR changes `.proto` files, OpenAPI YAML, or any handler that affects the wire contract.
- Before publishing a new major version of an API.
- Before deprecating a field or method.
- Periodic audit of an existing API for drift between spec and implementation.

## 2. Output format

Findings table (`Severity | Rule | Location | Evidence | Fix`) followed by a one-line summary, matching [security-reviewer §2](../security-reviewer/SKILL.md#2-output-format). Severities: **Critical** (wire-breaking in stable version), **High** (expensive convention violation), **Medium** (completeness gap), **Low** (polish). Full template and example table: [RECIPES.md §1](RECIPES.md#1-output-format).

## 3. Review approach

1. **Mechanical pass** (REST: `oasdiff breaking --flatten-allof`; gRPC: `buf breaking`, plus manual review for `protovalidate` CEL changes it ignores) - surfaces wire-breaking changes.
2. **Convention pass** - read the spec / proto files against the architect rules in §4.
3. **Completeness pass** - every endpoint, every model, every error has the metadata clients need (examples, descriptions, types).

## 4. What to check - by category

Full category-by-category checklists live in [RECIPES.md §2](RECIPES.md#2-what-to-check---by-category):

- **Versioning:** REST `/vN/` prefix; proto version in package path; additive vs breaking polarity (tightening requests / loosening responses breaks); deprecate before remove.
- **Field & method hygiene (proto):** never reuse field numbers (`reserved`); never change types or rename fields (ProtoJSON); no `oneof`/`repeated` flips; check `protovalidate` CEL diffs manually; `*_UNSPECIFIED = 0`; no primitive wrappers.
- **Error contracts:** REST `application/problem+json` (RFC 9457) with stable `type`, field list on 422, `correlation_id` on 5xx; gRPC centralized `status.Error` mapping.
- **Idempotency & concurrency:** `Idempotency-Key` on POST/PATCH, `ETag`/`If-Match` on PUT/PATCH, cursor pagination.
- **JSON shape & encoding:** `snake_case`, ISO 8601 with TZ, money as strings, canonical dashed UUIDs (v7 preferred), `null` != missing in PATCH.
- **OpenAPI completeness:** tags/summary/description, non-default responses, model `examples:`, `requestBody.required: true`, `securitySchemes`, `servers`/`info.contact`, `info.version` matching major.
- **gRPC service hygiene:** one service per file, `<Verb><Noun>Request`/`Response`, never `Empty` as input, cursor pagination on lists, justified streaming.
- **Documentation drift:** OpenAPI generated from code with CI snapshot test; generated gRPC code committed under `gen/`.

## 5. Tooling

Run these on the diff before the read pass; their output goes into the report.

| Tool | Catches |
|---|---|
| `buf breaking --against '.git#branch=main,subdir=proto'` | Wire/source-breaking changes in `.proto` files (blind spot: ignores `protovalidate` CEL tightening; `WIRE` mode also misses JSON-breaking field renames) |
| `buf lint` | proto3 style + Buf-style package naming |
| `oasdiff breaking <old> <new> --flatten-allof --fail-on ERR` | Wire-breaking changes in OpenAPI 3.0/3.1/3.2 (additions, removals, type and nullability changes, including changes hidden behind `allOf`); `WARN` marks changes the spec alone cannot confirm |
| `oasdiff changelog <old> <new>` | Every consumer-visible change, breaking and additive, for the report |
| `oasdiff validate openapi.yaml` | Per-RFC spec validity: bad types, missing required fields, unresolved `$ref`s |
| `redocly lint openapi.yaml` | OpenAPI 3.1 style and completeness rules (`oasdiff validate` does not lint) |
| Snapshot diff in CI | `assert(app.openapi() == snapshot)` per [fastapi-architect §10](../../frameworks/fastapi-architect/SKILL.md#10-testing) |

These run in CI per [rest-api-architect §15](../../protocols/rest-api-architect/SKILL.md#15-openapi-as-the-source-of-truth) and [protobuf-architect §8](../../encoding/protobuf-architect/SKILL.md#8-breaking-change-detection---buf-breaking-in-ci) - review they're actually wired and failing builds on findings.

## 6. What this skill does NOT do

- **Performance review.** Slow queries, blocking I/O - see [performance-reviewer](../performance-reviewer/SKILL.md).
- **Security review.** Auth, injection, secrets - see [security-reviewer](../security-reviewer/SKILL.md).
- **Architecture review.** Whether the API surface is shaped right at the boundary level - see [improve-codebase-architecture](../../refactoring/improve-codebase-architecture/SKILL.md).

This skill is about whether the contract is *stable and complete*, not whether the underlying implementation is fast or safe.

## 7. Cross-skill ties

- [rest-api-architect](../../protocols/rest-api-architect/SKILL.md) - REST rules this skill verifies.
- [protobuf-architect](../../encoding/protobuf-architect/SKILL.md) - proto rules + `buf breaking` / `buf lint`.
- [grpc-architect](../../protocols/grpc-architect/SKILL.md) - gRPC service-definition conventions + error codes.
- [fastapi-architect](../../frameworks/fastapi-architect/SKILL.md) / [gin-architect](../../frameworks/gin-architect/SKILL.md) / [nethttp-architect](../../frameworks/nethttp-architect/SKILL.md) - implementation skills; reviewer confirms code matches the contract.
- [security-reviewer](../security-reviewer/SKILL.md) - when contract issues are also security issues (tokens in query params, sensitive data in URLs), promote severity.
- [commit-author](../../workflows/commit-author/SKILL.md) - breaking changes get the `BREAKING CHANGE:` footer in the commit.
