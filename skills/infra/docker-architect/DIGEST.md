# docker-architect digest

Docker Engine 29, Compose v2 and BuildKit standards for writing or reviewing Dockerfiles and Compose files.

## Always-on rules

- Always multi-stage; the runtime stage copies only artifacts.
- Layer order least to most volatile. `.dockerignore` is mandatory.
- Final stage: non-root (UID >= 10000), `security_opt: [no-new-privileges:true]`, `--cap-drop=ALL`. `HEALTHCHECK` without assuming `curl` in distroless/slim.
- apt: `--no-install-recommends` and `rm -rf /var/lib/apt/lists/*` in the same `RUN`.
- Bases: Go `gcr.io/distroless/static-debian13:nonroot`; Python `python:3.14-slim` (pinned `uv` builder); Node `node:26-slim` (`node:24-slim` Maintenance LTS).
- Pin bases by digest in prod; Renovate refreshes them.
- BuildKit: cache, secret and bind mounts; here-docs for multi-line scripts. Build secrets from env.
- Build `linux/amd64` + `linux/arm64`.
- Compose v2: `compose.yaml` + `compose.override.yaml` (dev); `docker compose`; no `version:`; `depends_on` `service_healthy` requires working healthcheck.
- Named volumes for state; explicit networks; resource limits on every service.
- Restart `unless-stopped` (long-running), `no` (batch). Exec-form `ENTRYPOINT`/`CMD` + `stop_grace_period`; `init: true` if spawning children; `TZ=Etc/UTC`.
- Logs: `json-file` with size/count rotation, or `journald`.
- Ports: publish only for external clients. HTTP via proxy by hostname; dev on `127.0.0.1`, dynamic (`127.0.0.1::5432`) or reserved range.
- Deploys reference digests. Tags: semver, `latest`/`1.2` aliases, CI `:<short-sha>`.
- `sbx` sandboxes for unsupervised agents: microVM, private engine. Direct mounts rw (`--clone` for isolated copy); keys via `sbx secret set`; network deny-by-default.
- Programmatic Docker: `moby/client` (Go) or `docker` SDK (Python), not CLI parsing.
- Trivy scan in CI; `.trivyignore` for documented exceptions; SBOM + Cosign signing on releases.

## Hard constraints

- Never ship the toolchain or run as root in the runtime stage.
- Never bake secrets into layers (use `--mount=type=secret` or orchestrator).
- Never put dev conveniences in `compose.yaml` or use legacy `docker-compose`.
- Avoid alpine for Python (musl breaks scientific wheels).
- Never silent Trivy allowlists, rely on host TZ, or publish DB/cache/broker ports in prod.
- Never pass creds as env/files or mount host `docker.sock` into `sbx` (not a deploy/CI target).

Invoke the full skill when: writing/reviewing Dockerfiles or Compose files, adding Trivy/multi-arch, running `sbx`, or scaffolding a project (checklist).

Full guide: invoke the docker-architect skill.
