# secrets-architect: pinned stack & referenced tools

No tool version is mandated by this skill itself; every entry below is marked **unpinned (verify on adoption)** unless pinned in the consuming repository's `mise.toml` or OS package baseline.

| Tool / Format | Role | Version status |
|---|---|---|
| `sops` | Structured-file encryption for multi-host sync, backups, and team repos | Unpinned (verify on adoption) |
| `age` | Modern recipient-based encryption backend for `sops` | Unpinned (verify on adoption) |
| `pass` / `gopass` | Optional GPG/age-backed CLI password store for operator workflows | Unpinned (verify on adoption) |
| `systemd` (`LoadCredential=`) | Oneshot/service credential injection via `tmpfs` (`0400`, unit-scoped) | Unpinned (host OS; verify `LoadCredential=` support on adoption) |
| Docker Compose (`secrets:`, `build.secrets`) | Container runtime bind-mounted secrets and BuildKit build-time secrets | Unpinned (verify `fs.read` / Compose v2 behavior on adoption) |
| HashiCorp Vault / cloud KMS | Alternative centralized secret stores for team or production injection | Unpinned (verify on adoption) |
| `coreutils` (`printf`, `wc`, `sha256sum`, `find`) | No-newline writes, byte-length checks, trimmed hash verification, permission audits | Unpinned (host OS) |

## Cross-references

- Container / BuildKit mechanics and versions: [docker-architect/STACK.md](../docker-architect/STACK.md).
- CI secret injection and OIDC: [ci-cd-architect/STACK.md](../ci-cd-architect/STACK.md).
- Repo version pinning (`mise.toml`) and task wiring: [repo-tooling-architect/STACK.md](../../tooling/repo-tooling-architect/STACK.md).
