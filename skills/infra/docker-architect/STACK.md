# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| docker-engine | 29.5 | Container runtime + builder |
| docker-compose | 2 (v2 plugin) | Service orchestration - `docker compose` subcommand |
| buildx | 0.34 | Multi-arch builds, advanced BuildKit features |
| sbx (Docker Sandboxes) | current release | MicroVM sandboxes for coding agents - not for app runtime |
| trivy | 0.70 | Vulnerability + IaC + SBOM scanner - CI default |
| dockerfile syntax | `docker/dockerfile:1.10` | Latest BuildKit syntax (cache mounts, secrets, here-docs) |
| Go runtime base | `gcr.io/distroless/static-debian13:nonroot` | Static binary; ~2 MB; non-root (Debian 13) |
| Python runtime base | `python:3.14-slim` | Debian slim - pairs with pinned `uv` multi-stage |
| uv | `ghcr.io/astral-sh/uv:0.14.0` | Pinned builder-stage installer (or `@sha256` digest) |
| Node runtime base | `node:26-slim` | Debian slim - Active LTS (EOL Apr 2029; `node:24-slim` EOL Apr 2028) |

## Notes

- **`docker compose` (v2 plugin)** is the standard. The standalone `docker-compose` binary is deprecated.
- **File name:** `compose.yaml` + `compose.override.yaml` for dev (auto-merged).
- **Multi-arch default:** `linux/amd64` + `linux/arm64`.
- **Digest-pin base images** in production - refresh via Renovate / Dependabot.
- **Trivy is the default scanner** - fail builds on `HIGH,CRITICAL` severities by default.
- **`HEALTHCHECK` on every service** - Compose `depends_on` conditions rely on them.

_Last reviewed: 2026-12-25_
_Skill version at last review: 1.8.0_
