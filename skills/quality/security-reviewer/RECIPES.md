# Security Reviewer - Reference Tables

Findings format, severity rubric, and tooling reference for [SKILL.md](SKILL.md). Loaded on demand.

## 1. Findings report format

```markdown
| Severity | Rule | Location | Evidence | Fix |
|---|---|---|---|---|
| Critical | SQL injection | `users/repo.py:42` | `f"SELECT ... {user_id}"` - string interpolation | Use parameter binding: `cur.execute("SELECT ... %s", (user_id,))` |
| High | Hardcoded secret | `config.go:18` | `apiKey := "sk-..."` | Move to env via `viper`; rotate the exposed key |
| Medium | Missing CORS allow-list | `main.py:34` | `allow_origins=["*"]` with credentials | Restrict to explicit origins per rest-api-architect §10 |
| Low | Outdated dep | `go.mod` | `golang.org/x/net v0.20.0` | Bump to current; Renovate will handle |
| High | Missing login rate limit | `auth.go:88` | No rate limit on `/login` | Add dual account + IP rate limits with progressive backoff; audit failures |
| Info | Defense in depth | `headers.go:22` | `Referrer-Policy` header omitted | Set `Referrer-Policy: no-referrer` on HTML responses |
```

End with a one-sentence summary: *"3 Critical, 2 High, 5 Medium; not safe to ship until Critical/High addressed."*

## 2. Severity rubric

- **Critical** - exploitable now, data loss / RCE / full account takeover possible.
- **High** - exploitable with realistic effort, partial compromise.
- **Medium** - exploitable in specific conditions, or significant defense gap.
- **Low** - best-practice gap, low impact alone but contributes to risk.
- **Info** - observation, hardening suggestion, defense in depth.

## 3. Tooling reference

| Tool | Language | Catches |
|---|---|---|
| `gitleaks` | All | Secrets in code and git history |
| `semgrep --config=auto` | All | Multi-language SAST patterns (1500+ rules out of the box) |
| `gosec` | Go | Go-specific issues (`G101`-`G505`) |
| `bandit` | Python | Python-specific issues (B101-B610) |
| `osv-scanner scan source .` | All | Cross-ecosystem lockfile CVE sweep (`scan:deps`, per `repo-tooling-architect §7`) |
| `govulncheck ./...` | Go | Reachable-CVE scan for Go modules (`scan:go`) |
| `trivy fs .` | All | Filesystem CVE scan, license check, IaC scan (`scan:fs`) |
| `uv audit --frozen` / `pip-audit` | Python | Lockfile advisories (`uv audit --frozen` for uv-managed repos, else `pip-audit`) |
| `pnpm audit` / `npm audit` | Node | Registry advisories at severity threshold (`scan:web`) |

- Run in CI, **not** in pre-commit hooks (most are too slow). `gitleaks` is the exception - fast enough for pre-commit.
- Per [repo-tooling-architect §5](../../tooling/repo-tooling-architect/SKILL.md#5-pre-commit-hooks---minimal-opt-in).

## 4. Extended review checks

| Area | Fail pattern | Pass pattern |
|---|---|---|
| OAuth2 / OIDC | Missing `code_challenge`, static/missing `state`, wildcard or prefix `redirect_uri` check | PKCE (`S256`), single-use session-bound `state`, exact `redirect_uri` allow-list match |
| Supply chain | `uses: org/action@v2` for third-party actions, unsigned release artifacts | Full 40-char commit SHA pin (`# v2.x`), SLSA provenance / Sigstore Cosign verification, SBOM attached |
| JS prototype pollution | Unchecked recursive merge / `obj[k] = v` from query, JSON, or form payloads | Reject `__proto__`, `constructor`, `prototype`; prefer `Map` or `Object.create(null)` for dynamic keys |
| GraphQL abuse | Unbounded nested queries, unlimited aliases/batching, prod introspection open | Max depth + complexity cost cap, alias/batch limits, disable introspection on private prod schemas |
| AI / LLM tool safety | Untrusted text concatenated into system prompt, unvalidated tool args, shell/SQL exec of model output | Data/instruction boundary, strict server-side arg validation, human confirmation on destructive tools, outbound/exfil limits |
