---
name: docker-architect
version: 1.9.0
description: Docker standards - multi-stage builds, per-language base defaults (distroless Go, slim Python/Node), BuildKit cache mounts, non-root, multi-arch amd64+arm64, digest-pinned bases, Trivy scanning, Compose v2, port publishing (loopback, dynamic, ephemeral range), Docker Sandboxes (sbx) for isolated coding agents. Use when writing or reviewing Dockerfiles or Compose files, or running an agent in a sandbox.
---

# Docker Architecture & Container Standards

Targets **Docker Engine 29**, **Compose v2**, **BuildKit** (default). Commands use `docker compose` (v2 plugin, no hyphen). File names use `compose.yaml`. Per-language Dockerfiles and BuildKit/multi-arch/Trivy commands in [RECIPES.md](RECIPES.md); pinned tool versions in [STACK.md](STACK.md).

## 1. Dockerfile fundamentals

- **Always multi-stage.** A build stage (toolchain + sources) and a final runtime stage that copies only the artifacts. Never ship the toolchain in the runtime image.
- **Layer order = least → most volatile.** Pin OS deps first, then language deps, then source. Source code changes invalidate the fewest layers possible.
- **`.dockerignore` is mandatory.** Excludes `.git/`, `node_modules/`, `.venv/`, build outputs, secrets, IDE files. Bad `.dockerignore` is the most common cause of bloated images and accidentally-leaked secrets.
- **Non-root USER.** Final stage runs as a dedicated, non-root user (UID ≥ 10000). Distroless `:nonroot` tag handles this; for Debian-based, `useradd -u 10001 -r app && USER 10001`.
- **`HEALTHCHECK`** on every long-running service. Distroless has no shell or `curl`, and `-slim` images omit `curl` - use a binary self-check subcommand (`["/app", "healthcheck"]`), a runtime stdlib HTTP probe (`python`/`node`), `pg_isready`, or orchestrator probes (e.g. Kubernetes `httpGet`). Compose `depends_on` conditions depend on healthchecks being correct.
- **No `RUN apt-get update` without install + cleanup in the same layer:** `RUN apt-get update && apt-get install -y --no-install-recommends X && rm -rf /var/lib/apt/lists/*`.

## 2. Base image selection

Per-language defaults:

| Language | Default base | Why |
|---|---|---|
| **Go** | `gcr.io/distroless/static-debian13:nonroot` | Static binary, ~2 MB image, non-root by default, no shell (smaller attack surface). Reach for `scratch` only after auditing CA certs + tzdata yourself. |
| **Python** | `python:3.14-slim` (debian slim) | Pinned `uv` in a builder stage, copy `.venv` to runtime. Avoid alpine - musl breaks several scientific wheels. |
| **Node** | `node:26-slim` (debian slim) | Active LTS (EOL Apr 2029); `node:24-slim` is Maintenance LTS (EOL Apr 2028). Node 22 hits EOL Apr 2027 - avoid for new projects. Alpine breaks too many native modules. |

**Always pin by digest in production:** `FROM python:3.14-slim@sha256:abc...`. Tags are mutable; digests aren't. Refresh digests via Renovate / Dependabot and review the diff.

## 3. BuildKit features

BuildKit is the default builder in Docker 29 - use **cache mounts** (survive layer invalidation), **secret mounts** (never `COPY` secrets into layers), **bind mounts** (read source without `COPY`), and **here-docs** (multi-line scripts) deliberately. Snippets in [RECIPES.md](RECIPES.md).

- **Build secrets come from the environment, not a `file:` outside the context.** A Compose `build.secrets` entry whose `file:` is outside the build context trips BuildKit/Bake's `fs.read` sandbox on `docker compose build` (`additional privileges requested: pass --allow=fs.read=…`). Use `environment: VAR` (the caller exports it); runtime `file:` secrets are unaffected.

## 4. Image security

- **No secrets baked in.** Build-time secrets go through `--mount=type=secret`. Runtime secrets come from the orchestrator (env, mounted file, secrets manager).
- **Drop capabilities** at runtime when possible (`--cap-drop=ALL --cap-add=NET_BIND_SERVICE`).
- **Prevent privilege escalation** with `--security-opt=no-new-privileges:true` (Compose: `security_opt: [no-new-privileges:true]`) so setuid/setgid binaries inside the container cannot gain extra privileges.
- **Read-only root filesystem** for stateless services (`--read-only` + tmpfs for `/tmp`).
- **Scan every image in CI** (see §10).
- **Rootless Docker / Podman:** prefer rootless mode on dev workstations and shared hosts so a container escape stays inside an unprivileged user namespace (`subuid`/`subgid`, socket at `$XDG_RUNTIME_DIR/docker.sock` or `podman.sock`). Caveats: ports `<1024` need `net.ipv4.ip_unprivileged_port_start` or a proxy above 1024, and bind-mounted host UIDs map differently.

## 5. Multi-arch builds

Always build `linux/amd64` + `linux/arm64`. Cloud is largely arm64-friendly now (Graviton, Ampere); local dev on Apple Silicon is arm64-native. Pass `--provenance=mode=max --sbom=true` on `docker buildx build` so BuildKit attaches SLSA provenance and SPDX SBOM attestations to the pushed manifest - full command + cache options in [RECIPES.md](RECIPES.md#multi-arch-build).

## 6. Compose patterns (v2)

- **File name:** `compose.yaml` (long extension), with `compose.override.yaml` for dev-only additions. Compose auto-merges them.
- **Command:** `docker compose up` (v2 plugin, integrated). The legacy `docker-compose` standalone binary is deprecated - don't use it.
- **No `version:` key.** Compose v2 ignores it; remove from any file you touch.
- **`depends_on` with conditions** (example in [RECIPES.md](RECIPES.md#compose-depends_on-with-conditions)) requires `db` to define a working `healthcheck`. `depends_on` without `condition:` only orders startup - doesn't wait for readiness.
- **Named volumes for stateful data** (`db-data:`), bind mounts only for source-code hot-reload in dev.
- **Networks:** declare them explicitly; don't rely on the default network for anything non-trivial.
- **Secrets and configs:** use `secrets:` and `configs:` top-level blocks for production-shaped local runs. A non-root Compose secret on non-swarm is a bind mount opened directly by the container UID - avoid blanket `644` (world-readable on shared hosts and rejected by strict apps). Prefer `0400`/`0600` owned by the reader UID, `0640` + `group_add`, rootless Docker, or an init-copy to `tmpfs` (see [secrets-architect](../secrets-architect/SKILL.md)). A frontend stage that fetches a private registry must `COPY` its `.npmrc` (and `pnpm-workspace.yaml`) **before** `pnpm install`, or the token/policy is missing at install time.

## 7. Runtime defaults

- **Resource limits** on every service (`deploy.resources.limits.memory`, `cpus`). Unbounded containers eat hosts.
- **Logging driver:** `json-file` with size + count rotation, or `journald` on Linux hosts. Production typically forwards to a log aggregator.
- **Restart policy:** `unless-stopped` for long-running services; `no` for batch jobs.
- **Exec-form `ENTRYPOINT`/`CMD` + graceful shutdown:** always use JSON exec form (`ENTRYPOINT ["/app"]`, `CMD ["node", "dist/index.js"]`), never shell form (`CMD node ...`), which wraps `/bin/sh -c` as PID 1 and swallows `SIGTERM` until Docker sends `SIGKILL` after the grace timeout. Set `stop_grace_period` (e.g. `30s`) to match the app's drain timeout.
- **Init process:** single-process containers; no init system unless the app forks. When the app spawns child processes, add `--init` / `tini` (or `init: true` in Compose) - prevents zombie processes.
- **TZ:** set `TZ=Etc/UTC` explicitly in the image; never rely on host timezone.
- **Programmatic Docker access:** application and worker code that inspects containers, reads stats or logs, or manages volumes and networks should call the Engine SDK (`github.com/moby/moby/client` + `stdcopy.StdCopy` in Go; `docker` SDK in Python) instead of shelling out to `docker` and parsing `--format` templates. Reserve the CLI for `docker compose` orchestration or runners that also support rootless `podman`.

## 8. Dev vs prod

- `compose.yaml` - production-shaped baseline (images by digest, no source bind mounts, prod env defaults).
- `compose.override.yaml` - dev-only additions: bind-mount source for hot reload (or prefer Compose `develop.watch` with `sync`, `sync+restart`, and `rebuild` actions for cleaner cross-platform file syncing without host `node_modules`/`.venv` collisions), expose ports for debuggers, pull secrets from `.env.local`.
- Compose loads both automatically with `docker compose up`. To run *prod-only*, use `docker compose -f compose.yaml up` (skip the override).
- **Never bake dev conveniences into the main file.** That's how mounting `./` into prod ships.

## 9. Registry & tagging

- **Production deploys reference image digests** (`@sha256:...`), not tags. Tags are for humans; digests are for machines.
- **Human-facing tags follow semver** (`1.2.3`) plus a moving `latest` and `1.2` major/minor aliases for local convenience.
- **CI also pushes `:<short-sha>`** for traceability - easy to roll back to a specific commit.
- **Sign images** with Cosign for prod-bound registries. Verify on pull in the deployment platform. For CI wiring of Cosign OIDC signing, Buildx attestations, and Trivy publishing, see [ci-cd-architect §9](../ci-cd-architect/SKILL.md#9-build--artifact-publishing).

## 10. Vulnerability scanning - Trivy

- **Default scanner: `aquasecurity/trivy`.** Open-source, fast, scans images + filesystems + IaC.
- **CI step on every push** (`trivy image --severity HIGH,CRITICAL --exit-code 1 ...`) - full command in [RECIPES.md](RECIPES.md).
- **Ignore file** (`.trivyignore`) for documented, accepted exceptions - never silent allowlists.
- **SBOM:** emit at build time with Buildx `--sbom=true` (see §5) or scan built images with `trivy image --format spdx-json --output sbom.json ...` and attach to releases (CI publishing flow in [ci-cd-architect §9](../ci-cd-architect/SKILL.md#9-build--artifact-publishing)). Required for supply-chain compliance.

## 11. Language-specific recipes

Reference Dockerfiles for **Go (distroless)**, **Python (uv, debian slim)**, and **Node (debian slim)** live in [RECIPES.md](RECIPES.md).

## 12. Docker Sandboxes (isolated coding agents)

Docker Sandboxes (`sbx` CLI) run an AI coding agent in a **microVM** with its own kernel, filesystem and private Docker Engine. Use them to let an agent run unsupervised, never to run your own services: they are not a deploy target, a CI builder or a Compose replacement. Commands in [RECIPES.md](RECIPES.md#docker-sandboxes-sbx).

- **Workspace mode is a decision.** Default (direct) mounts the working tree **read-write**: edits land live, review them as a `git diff`. Use `--clone` (repo mounted read-only, private in-VM clone) when several agents share a repo or the tree must stay untouched.
- **Credentials never enter the VM.** Store keys with `sbx secret set <service>` (OS keychain); the host proxy injects them into outbound requests. Never pass keys as env vars or files into the sandbox.
- **Network is deny-by-default.** Keep Balanced or Locked Down; allow hosts one at a time (`sbx policy allow network <host>`), inspect with `sbx policy ls`. No blanket allow rules.
- **The agent has sudo inside the VM.** That is contained; the boundary is what you mount or forward. Don't forward `SSH_AUTH_SOCK` or share the skills store read-write unless needed.
- **Its Docker is not yours.** Containers the agent builds run on the sandbox's engine with no path to the host daemon. Never mount the host `docker.sock` into a sandbox to "help" it.
- **Sandboxes persist** after the agent exits (state kept). `sbx rm` reclaims disk and is irreversible; `sbx run --rm` for throwaway sessions.

## 13. Publishing ports

A host port is needed only by a client outside Docker. Everything else talks over a Compose network by service name.

- **Publish nothing by default.** Container to container uses `<service>:<container-port>`; that path needs no `ports:`.
- **Container ports need not be unique.** Each container has its own IP, so ten services can all listen on 8080. Only host ports collide.
- **HTTP goes through a reverse proxy, not a host port.** One proxy per machine on 80/443 routes by hostname. See [traefik-architect](../traefik-architect/SKILL.md).
- **Never publish a database, cache or broker in production.** Reach it with `docker exec <container> psql`, a throwaway client on the network (`docker run --rm --network <net> postgres:18 psql ...`), or an SSH tunnel for a GUI.
- **Bind to loopback** when only the host needs a port: `127.0.0.1:5432:5432`. A bare `5432:5432` listens on every interface and bypasses host firewalls such as `ufw`.
- **Let Docker choose for dev and tests:** `127.0.0.1::5432` picks a free host port; a range (`127.0.0.1:41000-41099:5432`) picks the first free one in it. Read it with `docker compose port <service> 5432`.
- **Fix a port only for a known client:** a backend run on the host whose `.env` points at it, a saved GUI connection, a public non-HTTP service (SSH, game servers, a `localhost:5000` registry).
- **Keep fixed ports out of the ephemeral range** (`sysctl net.ipv4.ip_local_port_range`, default 32768-60999), or reserve them with `net.ipv4.ip_local_reserved_ports` in `/etc/sysctl.d/`. Otherwise an outgoing connection can hold the port while the stack is down, and `up` fails.
- **Record fixed ports in one per-machine list.** Dynamic, routed and internal ports are not recorded.

| Client | Host port |
|---|---|
| Another container | none, service name |
| Browser, HTTP client | none, proxy hostname |
| Host tool, ad hoc | dynamic (`127.0.0.1::<port>`) or none (`docker exec`) |
| Host-run dev backend, saved GUI | fixed, loopback, reserved range |
| External non-HTTP client | fixed, listed |

## New project checklist

When scaffolding a new project, use [CHECKLIST.md](CHECKLIST.md) to walk through decisions on restart policies, resource limits, healthchecks, security, and registry setup.
