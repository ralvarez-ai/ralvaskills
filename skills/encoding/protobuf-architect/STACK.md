# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

This skill pins the **language-agnostic** proto toolchain. Per-language code-generation plugins are pinned in your repo's `buf.gen.yaml`; the versions below are sane current defaults.

| Dependency | Version | Purpose |
|---|---|---|
| proto syntax | proto3 (Editions 2023/2024 supported) | Schema language |
| buf CLI | 1.76.0 | Lint, breaking-change detection, code generation, format |
| `buf.yaml` schema | v2 | Module config format |
| `buf.gen.yaml` schema | v2 | Generation config format |
| protovalidate spec | 1.2 | CEL-based validation constraints (`buf/validate/validate.proto`) |
| protovalidate-go (Go runtime) | 1.2 | Runtime validation for Go-generated code |
| protoc-gen-go (plugin) | 1.36 | Go message generator (referenced from `buf.gen.yaml`) |
| protoc-gen-go-grpc (plugin) | 1.6 | Go gRPC service generator |
| google.golang.org/protobuf | 1.36 | Go runtime - see [go-architect](../../languages/go-architect/STACK.md) |

## Notes

- **No raw `protoc` invocations.** All generation goes through `buf generate` and `buf.gen.yaml`. The `protoc` binary is not pinned because `buf` orchestrates plugins directly.
- **Plugin versions** for code generation are pinned in `buf.gen.yaml` per-repo. The versions above are sane defaults; specific projects may pin different versions to match their language runtime.
- **`protovalidate` replaces the deprecated `protoc-gen-validate` (PGV).** CEL expressions are more expressive and the runtime is actively maintained.
- **Buf Schema Registry (BSR)** is the upgrade path when you publish schemas to external consumers. Skip until you genuinely need centralized schema distribution.
- **Per-language runtime libraries** (e.g. `protovalidate-go`, `protovalidate-python`, `protovalidate-java`) are pinned in the language-architect STACK or the consuming project's manifest.

_Last reviewed: 2027-01-01_
_Skill version at last review: 1.4.0_
