# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

This skill pins **protocol-level** versions (gRPC spec, codes) and **Go-specific** runtime libraries. Other languages (Python `grpcio`, Java, Rust, etc.) follow the same protocol-level conventions with their own runtimes; pin those in the consuming project's manifest.

| Dependency | Version | Purpose |
|---|---|---|
| gRPC protocol | HTTP/2 + Protobuf wire format | Spec |
| google.golang.org/grpc | 1.81 | Go runtime - see [go-architect](../../languages/go-architect/STACK.md) |
| google.golang.org/grpc/cmd/protoc-gen-go-grpc | 1.6 | Go service stub generator (referenced from `buf.gen.yaml`) |
| buf.build/go/protovalidate (Go) | 1.2 | Server-side request validation engine |
| github.com/grpc-ecosystem/go-grpc-middleware/v2 | 2.x | Interceptors (`interceptors/protovalidate`, `recovery`, `logging`) |
| grpcurl | 1.9 | Command-line client for ad-hoc requests + reflection debugging |
| buf CLI | 1.76.0 | Schema lint/breaking/codegen per [protobuf-architect](../../encoding/protobuf-architect/STACK.md) |
| grpc-health-protocol | v1 | `grpc.health.v1.Health` service - always on |

## Notes

- **Vanilla gRPC, not Connect-RPC.** Browser callers and gRPC-Web are out of scope here. If browser support becomes a requirement, [Connect-RPC](https://connectrpc.com) is the documented upgrade path (same `.proto` files, additional generator).
- **Protocol design comes from [protobuf-architect](../../encoding/protobuf-architect/SKILL.md).** This skill targets the runtime behavior of services that already follow proto3 + Buf conventions.
- **Validation library:** `protovalidate-go` server-side via `github.com/grpc-ecosystem/go-grpc-middleware/v2/interceptors/protovalidate` (unary + stream). Don't hand-write validation in handlers; field constraints live in `.proto` files (see [protobuf-architect §5](../../encoding/protobuf-architect/SKILL.md#5-validation---protovalidate-cel)).
- **REST is a separate OpenAPI surface, not generated from proto.** `grpc-gateway` is out of scope; use Connect-RPC when browser or gRPC-Web callers need to speak the `.proto` contract directly (see [connectrpc-architect](../connectrpc-architect/SKILL.md)).
- **Per-language runtimes** (Python `grpcio`, Java `grpc-java`, Rust `tonic`) follow the same protocol conventions; pin those in the consuming project's `pyproject.toml` / `pom.xml` / `Cargo.toml`.

_Last reviewed: 2027-01-01_
_Skill version at last review: 1.4.0_
