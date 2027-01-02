# secrets-architect digest

One external secrets store (`$SECRETS_DIR`, default `$HOME/.local/share/secrets`) consumed by reference. Repos, `.env` files and container environments hold paths, never values.

## Always-on rules
- Match the mechanism to the consumer: Compose `secrets:` for container files read through `<VAR>_FILE`; `LoadCredential=` for systemd units; `$SECRETS_DIR` path for shell and go-task; plain writable bind mount for writable state; host repo secret for CI.
- Build a path default as `${SECRETS_DIR:-$HOME/.local/share/secrets}`; keep `SECRETS_DIR` defined once in the stack `.env`.
- Build secrets come from `environment: VAR` with the caller exporting `VAR`.
- Layout is `<kind>/<owner>/<name>`; dirs `0700`, files `0600`/`0400`. Avoid blanket `0644` (world-readable, breaks strict apps); prefer matching UID, `0640` + `group_add`, rootless Docker, or init-copy to `tmpfs`.
- Write secrets with `printf '%s'` (no trailing `\n` from `echo`). Encrypt plaintext stores at rest (`sops`/`age`, OS keyring, KMS/Vault) for sync/backups; rotate quarterly or on exposure.
- Check the reader's UID/GID (`docker inspect <ctr> --format '{{.Config.User}}'`) before choosing a mode.
- Path variables end in `_FILE`; names are specific; secret file names are lowercase, hyphenated, no extension.
- Verify secret content, not the filename.
- Go modules (`contents:read`) and npm `@scope/*` (`read:packages`) need separate tokens.
- Migration per secret: inventory consumer, place file, pick mechanism, wire, remove value from `.env`/repo, verify, document, commit.
- Verify live: config renders (`compose.yaml`); recreate and observe; prove credential path, not fallback; compare `sha256sum` of trimmed host file vs mounted `/run/secrets/<name>` (never container env); run `docker compose build`, not just `config`.

## Hard constraints
- No secret value in git, in a `.env`, or in a container environment.
- Never `file:` a build secret outside the build context; source it from the environment.
- Don't blanket `chmod 0600` or blanket `chmod 0644`; match reader UID/GID or init-copy to `tmpfs`.
- Never mount GitHub tokens on `go build` to fix a missing `/go/pkg/mod` cache mount; BuildKit shares it when both `RUN` steps declare it.
- Compose `secrets:` on non-swarm is a bind mount; `mode:`, `uid:`, `gid:` are ignored, only the host file mode matters.
- systemd `EnvironmentFile` does not expand variables; use `%h/.local/share/secrets/…` or `LoadCredential`.
- Moving a bind-mounted file does not affect a running container; recreate it before trusting "it still works".

Invoke the full skill when: wiring a credential into a repo, container, systemd unit or CI job; migrating secrets out of `.env` or git; or auditing the secrets store.

Full guide: invoke the secrets-architect skill.
