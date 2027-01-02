# API Contract Reviewer - Reference & Recipes

Output template, severity rubric, and category-by-category review checklists for [SKILL.md](SKILL.md).

## 1. Output format

Same shape as [security-reviewer §2](../security-reviewer/SKILL.md#2-output-format) - findings table with severity, then a one-line summary.

```markdown
| Severity | Rule | Location | Evidence | Fix |
|---|---|---|---|---|
| Critical | Breaking change to v1 | `proto/orders/v1/order.proto:23` | Field `status` type changed `string` → `int32` | Revert; introduce `status_v2` as a new field in v1, deprecate `status`, or bump to v2 |
| High | Versioning mismatch | `openapi.yaml` | Endpoint `/orders` lacks `/v1/` prefix | Add `/v1/` prefix per rest-api-architect §4 |
| Medium | Missing OpenAPI example | `openapi.yaml:42` | `CreateOrderRequest` has no `examples:` | Add a realistic example - drives SDK gen + docs |
| High | Inconsistent error shape | `openapi.yaml` | 404 returns `{detail: ...}` while 422 returns RFC 9457 | Standardize on RFC 9457 per rest-api-architect §7 |
| Low | Missing parameter description | `openapi.yaml:68` | Query param `status` lacks `description:` | Document allowed values and default behavior |
```

Severity guide:

- **Critical** - wire-breaking change in a stable version (clients break on deploy).
- **High** - convention violation that's expensive to fix later (versioning, error shape).
- **Medium** - completeness gap that hurts client experience (missing examples, undocumented errors).
- **Low** - polish (inconsistent casing, missing descriptions).

## 2. What to check - by category

### Versioning

Per [rest-api-architect §4](../../protocols/rest-api-architect/SKILL.md#4-versioning---url-prefix) and [protobuf-architect §4](../../encoding/protobuf-architect/SKILL.md#4-versioning):

- **REST:** every endpoint under `/v1/`, `/v2/`, etc. Not in headers, not in query params.
- **gRPC / proto:** version is part of the package path (`acme.shop.orders.v1`), never appended to message names (`OrderV1` is wrong).
- **Additive changes don't bump the version** - new optional *request* field (with a default), new *response* field (when clients ignore unknown fields), new endpoint, new RPC method. A new **enum value** is additive only when consumers handle unknown values (open-enum / default fallback; proto forward-decoding per `protobuf-architect §4` does not automatically apply to REST/OpenAPI SDKs).
- **Breaking changes always bump the major version** - field removal or rename, type change, semantic change, **tightening a request** (optional -> required, nullable -> non-null, narrower range/pattern/length, removing an enum or `oneOf` variant), or **loosening a response** (required -> optional, non-null -> nullable, adding an enum or `oneOf` variant that breaks strict deserializers or exhaustive switches). New `vN` package + run side-by-side.
- **Deprecate before remove** - add `[deprecated = true]` (proto) or `deprecated: true` (OpenAPI), set `Deprecation` / `Sunset` headers (RFC 9745 / 8594) for REST.

### Field & method hygiene (proto)

Per [protobuf-architect §3](../../encoding/protobuf-architect/SKILL.md#3-field-numbering--reservation-discipline):

- **Field numbers never reused.** Removed field → `reserved N;` + `reserved "name";`.
- **Field type never changed.** `int32 → string` is wire-breaking even if the runtime value fits both.
- **Field renames break JSON encodings.** Even when `WIRE` mode passes, renaming a field breaks ProtoJSON, `json_name`, and Connect-JSON clients. Never rename in place.
- **No `oneof` moves or `repeated` <-> scalar changes.** Moving a field into or out of `oneof` breaks source compatibility and merge semantics; toggling `repeated` breaks generated APIs and message semantics.
- **`protovalidate` CEL tightening is breaking.** Adding `(buf.validate.field).required = true`, lowering `max_len`, or tightening patterns/CEL rules passes `buf breaking` but breaks live callers - check these diffs manually.
- **Field numbers 1-15** reserved for fields read on every request (1-byte wire encoding).
- **Enum: `*_UNSPECIFIED = 0` mandatory.** Enum value names `UPPER_SNAKE_CASE` prefixed with the enum name.
- **No primitive wrappers** (`StringValue`, `Int32Value`) - use `optional` instead.

### Error contracts

Per [rest-api-architect §7](../../protocols/rest-api-architect/SKILL.md#7-error-contracts---rfc-9457-problem-details) for REST and [grpc-architect §2](../../protocols/grpc-architect/SKILL.md#2-error-handling---statuserror-with-codes) for gRPC:

- **REST: every error returns `application/problem+json`** (RFC 9457) - `type`, `title`, `status`, `detail`, `instance`, `correlation_id`. Never `{"detail": "..."}` and `{"errors": [...]}` mixed in one API.
- **gRPC: `status.Error` with a standard code.** Domain-error → code mapping is centralized; no handler invents its own.
- **`type` URLs are stable** once published - clients switch on them.
- **422 validation errors include the structured field list** per rest-api-architect §7.
- **5xx responses always include `correlation_id`** ties to server logs.

### Idempotency and concurrency

Per [rest-api-architect §8](../../protocols/rest-api-architect/SKILL.md#8-idempotency---idempotency-key-mandatory) and [§9](../../protocols/rest-api-architect/SKILL.md#9-concurrency-control---etag--if-match-mandatory):

- **`Idempotency-Key` mandatory on POST/PATCH.** Missing → `400`. Documented in OpenAPI as a required header.
- **`ETag` + `If-Match` mandatory on PUT/PATCH.** Stale → `412`. Documented.
- **Cursor pagination, not offset.** Documented `next_cursor` and `limit` in response.

### JSON shape & encoding

Per [rest-api-architect §12](../../protocols/rest-api-architect/SKILL.md#12-content-negotiation--encoding):

- **`snake_case` JSON field names.**
- **ISO 8601 timestamps**, string-encoded with timezone.
- **Money as strings** (`"99.99"`), never JSON numbers.
- **UUIDs as canonical hex with dashes**, UUID v7 preferred.
- **`null` ≠ missing** - both are documented behaviors in PATCH.

### OpenAPI completeness (REST)

- **Tag, summary, description on every operation.** They drive docs and SDK code-gen.
- **`responses:` documents non-default codes** (`401`, `403`, `404`, `409`, `412`, `422`).
- **`examples:` on every request / response model.** SDKs render them; integration tests use them.
- **`requestBody.required: true`** when the body is mandatory - default is `false`, easy to miss.
- **`securitySchemes` declared** (Bearer / OAuth2) and referenced per-endpoint.
- **`servers:` and `info.contact` set** - these aren't FastAPI defaults but matter for published specs.
- **`info.version` matches the API major version** (`1.0.0`, not `0.1.7`).

### gRPC service hygiene

Per [grpc-architect §1](../../protocols/grpc-architect/SKILL.md#1-service-definition):

- **One service per file.**
- **Every RPC takes a `<Verb><Noun>Request` and returns `<Verb><Noun>Response`.** Never `google.protobuf.Empty` as input.
- **`ListXRequest`/`ListXResponse` use cursor pagination** matching REST conventions.
- **`google.protobuf.Empty`** only for fire-and-forget responses with no useful return.
- **Streaming pattern justified** in proto comments (server-stream vs client-stream vs bidi).

### Documentation drift

The spec is the contract; drift between code and spec is a contract failure:

- **OpenAPI generated from code, not hand-written.** Per [rest-api-architect §15](../../protocols/rest-api-architect/SKILL.md#15-openapi-as-the-source-of-truth).
- **Snapshot test in CI:** the spec is asserted against a committed snapshot file. Any change is reviewed.
- **gRPC equivalent:** generated code is committed under `gen/` per [protobuf-architect §6](../../encoding/protobuf-architect/SKILL.md#6-code-generation---buf-generate--bufgenyaml). PR shows the generated diff alongside the proto diff.
