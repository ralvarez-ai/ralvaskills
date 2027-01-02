# Docker Recipes

Reference Dockerfiles for the per-language patterns in [SKILL.md](SKILL.md).

## Go (multi-stage, distroless)

```dockerfile
# syntax=docker/dockerfile:1.10
FROM --platform=$BUILDPLATFORM golang:1.27-alpine AS build
ARG TARGETOS
ARG TARGETARCH
WORKDIR /src
COPY go.mod go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download
COPY . .
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH \
    go build -trimpath -ldflags="-s -w" -o /out/app ./cmd/app

FROM gcr.io/distroless/static-debian13:nonroot
ENV TZ=Etc/UTC
COPY --from=build /out/app /app
USER nonroot:nonroot
# Distroless has no shell/curl; implement a lightweight self-check subcommand
# or rely on orchestrator probes (e.g. Kubernetes httpGet).
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD ["/app", "healthcheck"]
ENTRYPOINT ["/app"]
```

Cross-compiling pure-Go binaries with `--platform=$BUILDPLATFORM` avoids slow/flaky QEMU emulation for `arm64`, and mounting `/go/pkg/mod` on `go build` reuses the cached modules from `go mod download`.

## Python (multi-stage, uv, debian slim)

```dockerfile
# syntax=docker/dockerfile:1.10
FROM python:3.14-slim AS build
# Pin an exact tag (or @sha256 digest) and refresh via Renovate; never :latest.
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv
WORKDIR /app
ENV UV_LINK_MODE=copy
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --frozen --no-install-project --no-dev
COPY . .
RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --no-dev

FROM python:3.14-slim
RUN useradd -u 10001 -r app
ENV TZ=Etc/UTC PATH="/app/.venv/bin:$PATH"
COPY --from=build --chown=app:app /app /app
WORKDIR /app
USER 10001
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"]
ENTRYPOINT ["python", "-m", "myapp"]
```

## Node (multi-stage, debian slim, npm ci)

```dockerfile
# syntax=docker/dockerfile:1.10
FROM node:26-slim AS base
WORKDIR /app
COPY package.json package-lock.json ./

FROM base AS build
RUN --mount=type=cache,target=/root/.npm npm ci
COPY . .
RUN npm run build

FROM base AS prod-deps
RUN --mount=type=cache,target=/root/.npm npm ci --omit=dev

FROM node:26-slim
RUN useradd -u 10001 -r app
ENV TZ=Etc/UTC NODE_ENV=production
WORKDIR /app
COPY --from=build --chown=app:app /app/dist /app/dist
COPY --from=prod-deps --chown=app:app /app/node_modules /app/node_modules
COPY --chown=app:app package.json ./
USER 10001
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD ["node", "-e", "fetch('http://127.0.0.1:3000/healthz').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"]
ENTRYPOINT ["node", "dist/index.js"]
```

For Debian 13 distroless Node runtimes, swap the final stage to `gcr.io/distroless/nodejs24-debian13:nonroot` or `nodejs26-debian13:nonroot` (drop `useradd`; use `USER nonroot:nonroot`).

## BuildKit features (reference)

- **Cache mounts** survive layer invalidation:
  ```dockerfile
  RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen
  ```
- **Secret mounts** - never `COPY` secrets into layers:
  ```dockerfile
  RUN --mount=type=secret,id=npmrc,target=/root/.npmrc npm ci
  ```
- **Bind mounts** to read source without `COPY`:
  ```dockerfile
  RUN --mount=type=bind,source=.,target=/src go build -o /out/app ./cmd/app
  ```
- **Here-docs** for multi-line scripts:
  ```dockerfile
  RUN <<EOF
  apt-get update
  apt-get install -y --no-install-recommends ca-certificates
  rm -rf /var/lib/apt/lists/*
  EOF
  ```

## Multi-arch build

```bash
docker buildx create --use --name multiarch
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  --provenance=mode=max \
  --sbom=true \
  --tag ghcr.io/org/app:1.2.3 \
  --push \
  .
```

Cache via `--cache-to type=gha` (GitHub Actions) or `type=registry,ref=ghcr.io/org/app:buildcache`.

## Trivy scan (CI)

```bash
trivy image --severity HIGH,CRITICAL --exit-code 1 ghcr.io/org/app:${SHA}
trivy image --format spdx-json --output sbom.json ghcr.io/org/app:${SHA}
```

## Compose `depends_on` with conditions

```yaml
services:
  app:
    depends_on:
      db:
        condition: service_healthy
```

This requires `db` to define a working `healthcheck`. `depends_on` without `condition:` only orders startup - doesn't wait for readiness.

## Docker Sandboxes (sbx)

```bash
sbx secret set anthropic                  # prompts for the key; kept in the OS keychain
sbx run claude                            # agent on the current dir, mounted read-write
sbx run claude --clone                    # private in-VM clone, repo read-only
sbx run --name claude-app                 # resume a named sandbox; add --rm for throwaway
sbx ls                                    # sandboxes, status, published ports, workspace
sbx exec claude-app curl -sS https://example.com   # run a command inside from the host
sbx policy ls                             # active network rules
sbx policy allow network registry.npmjs.org
sbx policy approval ls                    # pending blocked destinations
sbx stop claude-app && sbx rm claude-app  # rm deletes the VM; the host tree is untouched
```

Run `sbx` with no arguments for the live dashboard. Verify flags with `sbx <cmd> --help`; the agent's own name (`claude`, ...) comes from the supported-agents page of the Docker docs.
