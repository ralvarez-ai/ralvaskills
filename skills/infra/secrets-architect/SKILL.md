---
name: secrets-architect
version: 1.4.0
description: Secret-handling standards for one external store consumed by reference - consumer decision matrix (Compose secrets, *_FILE, systemd LoadCredential, plain bind mount, CI), permission/uid rules, at-rest encryption and rotation, trailing-newline safety, naming, migration workflow, live verification, pitfalls. Use when wiring a credential into a repo, container, systemd unit or CI job, migrating secrets out of .env or git, or auditing a secrets store.
---

# Secrets Architect

**Every credential lives in one secrets store, outside every repo. Consumers read it by reference - never a copied value.** No secret value in git, in a `.env`, or in a container environment.

Targets **`$SECRETS_DIR`** (default `$HOME/.local/share/secrets` or `<secrets-dir>`) as the portable external store. This skill covers layout, permissions, consumer wiring, at-rest protection, rotation, and verification. Referenced tools and formats are catalogued in [STACK.md](STACK.md).

## 1. Principles

- **One store, many consumers.** `$SECRETS_DIR` is the single source of truth; repos reference paths, never values.
- **Match the mechanism to the consumer** (see §3). The consumer's shape - file reader, env app, oneshot, shell, writable state, CI - picks the mechanism.
- **Paths have a default.** Build from `${SECRETS_DIR:-$HOME/.local/share/secrets}` so a stack works without a per-secret variable being defined.
- **Least privilege, respecting the reader's UID/GID.** Default `0600` (or `0400`); avoid blanket `0644` for non-root containers.
- **No trailing newlines in secret files.** Write with `printf '%s'` rather than `echo`, or trim on read.
- **Verify against the running system, not just the source.** The deployed artifact can lag the repo.
- **Nothing changes without a live check.** Config-render, recreate, and prove the secret was actually used.

## 2. The store: layout and permissions

Layout is **by kind, then owner** (`<kind>/<owner>/<name>`):

```
$SECRETS_DIR/                  # 0700
├── cloudflare/
│   ├── api/ddns-token         # 0600  API tokens
│   ├── tunnels/<tunnel-name>  # 0640  group_add (or 0400 matching reader UID)
│   └── r2/<owner>/...
├── github/{contents-read,ci-modules}
├── myapp/{postgres-password,database-dsn,jwt-secret,...}
├── ssh/  gpg/  bitwarden/  vpn/wireguard/  ...
```

- **Dirs `0700`, files `0600` (or `0400`)** by default, enforced by a `secrets:perms` task that walks the *whole* store (never a hardcoded list). Audit with separate checks so documented exceptions don't drown real drift:
  - Writable by group/other (must print nothing): `find "$SECRETS_DIR" -perm /022 -print`
  - World-readable files excluding public metadata and explicit allowlisted paths (must print nothing): `find "$SECRETS_DIR" -type f ! -name '*.pub' ! -name known_hosts ! -path "$SECRETS_DIR/allowlist/*" -perm /004 -print`
  - Group-readable files outside explicit `0640` `group_add` dirs: `find "$SECRETS_DIR" -type f ! -path "$SECRETS_DIR/shared-group/*" -perm /040 -print`
- **Non-root Compose secrets - avoid blanket `0644`.** World-readable files weaken isolation on shared hosts and backups, and strict apps (SSH keys, `.pgpass`, TLS private keys, `acme.json`) refuse modes looser than `0600`/`0400`. Check the reader's UID/GID (`docker inspect <ctr> --format '{{.Config.User}}'`) and pick in order of preference:
  1. **`0400`/`0600` owned by the reader UID** (dedicated service UID on the host).
  2. **`0640` owned by a shared group + Compose `group_add: [<gid>]`**.
  3. **Rootless Docker / userns remapping**, or an **init/entrypoint copy** (root reads `0400`, writes `0400` owned by the app UID into a `tmpfs` mount - required for strict apps like SSH/TLS/`.pgpass`).
  4. **`0644` only as a last resort** for non-strict apps on a single-tenant host inside a `0700`-enclosed parent directory, explicitly recorded in the allowlist.
- **No trailing newline.** `echo "tok" > file` appends `\n`, silently breaking Bearer tokens, JWT signing, HMACs, and HTTP headers. Write with `printf '%s' "$val" > file` (check length with `wc -c`) or strip trailing whitespace on read.
- **At-rest encryption & rotation.** Plaintext `$SECRETS_DIR` relies on full-disk encryption (LUKS/FileVault) and Unix perms; for multi-host sync, backups, or team repos, encrypt at rest with **`sops` + `age`**, an OS keyring, Vault, or cloud KMS, and decrypt on demand into `tmpfs`. Rotate quarterly (or immediately on suspected exposure): generate new credential -> stage/dual-accept -> update store and recreate consumers -> verify live -> revoke old credential -> record rotation date.
- **Verify a secret's content**, not its filename - a public key saved as the private key silently breaks push.

## 3. Consumer decision matrix

| Consumer | Mechanism | Key details |
|---|---|---|
| Container reads a file (runtime) | **Compose `secrets:`** | `secrets: <name> { file: ${SECRETS_DIR}/… }`; container sets `<VAR>_FILE: /run/secrets/<name>`. |
| Docker **build** reads a secret | Compose `build.secrets` → **`environment: VAR`** | **Never `file:` outside the build context** - BuildKit/Bake's `fs.read` sandbox refuses it on `docker compose build` (`additional privileges requested: pass --allow=fs.read=…`). Source from the environment. |
| App reads env vars, supports `_FILE` | **`<VAR>_FILE`** | Read `<VAR>_FILE` → set `<VAR>`. Verify the *image* supports it. |
| Postgres | `POSTGRES_PASSWORD_FILE` | Supported by the official / timescale image. |
| systemd oneshot | **`LoadCredential=`** | `LoadCredential=id:%h/.local/share/secrets/…`; script reads `$CREDENTIALS_DIRECTORY/id`. tmpfs, `0400`, unit-only. |
| Shell / go-task | `$SECRETS_DIR` path | go-task: `SECRETS_DIR: '{{.HOME}}/.local/share/secrets'`. |
| Writable runtime state | **Plain writable bind mount** | Compose `secrets:` and `LoadCredential` are read-only. |
| CI | Host repo secret | `docker/build-push-action` `secret-files:` / `--secret id=…,env=…`. |

**Compose secret shape:**

```yaml
services:
  cloudflared:
    environment:
      TUNNEL_TOKEN_FILE: /run/secrets/app-tunnel-token
    group_add: ["10001"] # example shared group matching 0640 host file
    secrets:
      - app-tunnel-token
secrets:
  app-tunnel-token:
    file: ${SECRETS_DIR}/cloudflare/tunnels/app
```

**Build vs runtime secrets.** A `file:` secret works at *runtime* (the daemon bind-mounts the host file) but not as a *build* secret when the path is outside the build context - Bake refuses to read it. For `build.secrets`, use `environment: VAR` and have the caller export `VAR` (via your shell or secret-loader wrapper). Two scopes are usually needed: Go modules want `contents:read` (`GH_PRIVATE_MODULES_TOKEN`), npm `@scope/*` packages want `read:packages` (`NODE_AUTH_TOKEN`) - separate secrets.

**Path preference:** put the default in the compose file (`${SECRETS_DIR}/...`) and keep `SECRETS_DIR=${SECRETS_DIR:-$HOME/.local/share/secrets}` once in the stack `.env` - then `.env` needs no per-secret variable. Nested defaults `${A:-${B:-C}}` work in Compose.

**systemd unit shape:**

```ini
[Service]
LoadCredential=ddns-token:%h/.local/share/secrets/cloudflare/dns/ddns
# script: TOKEN_FILE="${CREDENTIALS_DIRECTORY:-}/ddns-token" (fallback to $SECRETS_DIR for ad-hoc runs)
```

## 4. Naming conventions

- Path-holding variables end in **`_FILE`**; the container variable mirrors the app's expectation (`TUNNEL_TOKEN_FILE`, `POSTGRES_PASSWORD_FILE`).
- Prefer a **specific** name over a generic one (`CLOUDFLARE_APP_TUNNEL_TOKEN_FILE`, not `CLOUDFLARE_TUNNEL_TOKEN`).
- Secret file names are lowercase, hyphenated, no extension (`postgres-password`, `jwt-secret`, `access-key-id`).

## 5. Migration workflow (per secret)

1. **Inventory the consumer** - `git grep` the token/var; classify: container file / env app / systemd / shell / writable state / CI.
2. **Place the secret** under `<kind>/<owner>/<name>`, `0600` (written with `printf '%s'`, no trailing newline).
3. **Decide the mechanism** from §3. For a container, check the reader's UID/GID (§2) and pick `0400`/`0600` matching UID, `0640` + `group_add`, or init-copy to `tmpfs` (never blanket `0644`). For a *build* secret, never `file:` outside the context - source from the environment.
4. **Wire the consumer** to `${SECRETS_DIR}/...` (Compose secret / `LoadCredential` / `*_FILE`).
5. **Remove the value** from `.env` / repo; leave only the path (or nothing, if compose has the default).
6. **Verify** (§6). **Document** in the repo's Secrets section. **Commit** per repo.

## 6. Verification checklist

- **Config renders:** `docker compose -f <stack>/compose.yaml config` (with `SECRETS_DIR` unset) -> `file:` resolves to the store path, container `*_FILE` is set.
- **Permissions suffice for the reader:** the container UID/GID can open the file (`0400`/`0600` matching UID, `0640` + `group_add`, or init-copy to `tmpfs`).
- **Recreate + observe:** `up -d` -> logs show `Registered tunnel connection`, `listening`, healthy.
- **Prove the credential path, not a fallback:** run under systemd with the fallback pointed at `/nonexistent` - success means the credential path was taken.
- **Compare store vs live without printing values:** compare `sha256sum` of the trimmed host store file against `sha256sum` of the trimmed **mounted secret file inside the container** (`docker compose exec <svc> sh -c 'tr -d "\n" < /run/secrets/<name> | sha256sum'`), never a container env var.
- **Round-trip the data path:** run the real job and confirm the off-box upload.
- **Build secret reachable:** run `docker compose build` (not just `config`) - a `file:` build secret outside the context fails with `additional privileges requested`, an `environment:`-sourced one succeeds.

## 7. Pitfalls

1. **The deployed image can lag the repo.** `_FILE` support in the working tree but in no tag / published image means it isn't there. Check the artifact (`git tag --contains`, image symbols). If it lags, keep a transitional inline fallback and mark it for removal.
2. **Compose `secrets:` on non-swarm is a bind mount.** The container reads the host file *directly* with its own uid; `mode:`/`uid:`/`gid:` are ignored - only the host file mode matters.
3. **systemd `EnvironmentFile` does not expand variables.** `$SECRETS_DIR` stays literal - use `%h/.local/share/secrets/...`, or `LoadCredential`.
4. **`LoadCredential` specifiers:** `%h` expands in a real unit but *not* via `systemd-run -p LoadCredential=...` ("Credential source is invalid").
5. **Moving a bind-mounted file doesn't affect a running container** - it keeps the pinned inode until recreated, so "it still works" is not proof.
6. **Don't blanket `chmod 0600` or blanket `chmod 0644`.** Blanket `0600` breaks non-root readers (e.g. UID `65532`); blanket `0644` exposes secrets host-wide and breaks strict apps (SSH keys, `.pgpass`, TLS keys, `acme.json`). Match UID/GID (`0400`/`0640` + `group_add`) or init-copy to `tmpfs`.
7. **`.env` interpolation is inconsistent.** Compose expands `${VAR}` (and nested defaults); go-task supports `{{.HOME}}`; systemd does not expand at all.
8. **Verify secret content**, not the filename (§2).
9. **CI != local.** CI uses `docker/build-push-action`/`buildx`, not Compose; changing a Compose `file:` doesn't touch CI.
10. **Build secrets and the `fs.read` sandbox.** A `file:` build secret outside the build context fails on `docker compose build`; source it from the environment (`environment: VAR`) instead. Runtime `file:` secrets are unaffected (§3).
11. **Go modules and npm packages are different tokens** (scopes in §3); one token can't serve both. Wire `github_token` and `packages_token` separately.
12. **Don't widen Go build secret exposure to fix missing cache mounts.** BuildKit **does** share `/go/pkg/mod` across `RUN` steps whenever both steps declare `--mount=type=cache,target=/go/pkg/mod`. If `go build` fetches anonymously, add the `/go/pkg/mod` cache mount (and/or `-mod=readonly`) on `go build` - never mount the GitHub token onto the compile/codegen step.
13. **An `environment:`-sourced secret needs the caller to export the var.** A shell/task wrapper must export `GH_PRIVATE_MODULES_TOKEN` / `NODE_AUTH_TOKEN`; a bare `docker compose build` outside that environment needs them set.
14. **Trailing newlines break auth silently.** Writing secrets with `echo` appends `\n`; use `printf '%s'` and verify byte length (`wc -c`).

## 8. Out of scope

- **Container / Compose mechanics** → [`docker-architect`](../docker-architect/SKILL.md).
- **CI secret injection, OIDC over long-lived secrets** → [`ci-cd-architect`](../ci-cd-architect/SKILL.md).
- **Detecting leaked secrets in a diff** → [`security-reviewer`](../../quality/security-reviewer/SKILL.md).
- **Task runner / dotenv wiring** → [`repo-tooling-architect`](../../tooling/repo-tooling-architect/SKILL.md).
