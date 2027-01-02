---
name: security-reviewer
version: 1.5.0
description: Cross-language security review - injection, auth/authz, secrets, insecure defaults, deserialization, CSRF/SSRF/IDOR, dep vulns. Emits a Critical/High/Medium/Low report with file:line + fixes. Use when auditing a PR or pre-release.
---

# Security Reviewer

Reviews code for security issues before they reach production. This skill catches the issues that architect skills already encode rules against; it's the safety net. Findings table, severity rubric, and tooling reference in [RECIPES.md](RECIPES.md).

## 1. When to invoke

- User asks "review this for security", "audit", "is this safe", "any security issues".
- Pre-release review of a service touching auth, payments, PII, or external integration.
- After dependency updates that include security advisories.
- New endpoint, new auth flow, new SQL query - anything where the failure mode is "data leaks" or "user gets owned".

## 2. Output format

Structured findings report - one row per finding with severity, rule, location, evidence, and fix. Layout + severity rubric + closing summary in [RECIPES § 1-2](RECIPES.md#1-findings-report-format).

## 3. Review approach

Two passes:

1. **Tool pass** - run static analyzers, then read their output. They catch low-hanging fruit fast.
2. **Read pass** - read the actual diff (or files in scope), checking the categories in §4. Tools miss intent; the read pass finds most real issues.

## 4. What to check - by category

### Injection

- **SQL injection.** Per [sql-architect §4](../../databases/sql-architect/SKILL.md#4-query-patterns) and [§8](../../databases/sql-architect/SKILL.md#8-security): every query uses parameter binding. Grep for f-strings, format-strings, concatenation in SQL. `WHERE id = '${userId}'` is a fail; `WHERE id = $1` is a pass.
- **Command injection.** Any `subprocess.run(..., shell=True)`, `os.system`, `exec.Command("sh", "-c", userInput)`. Use list-form args.
- **Template injection.** `Jinja2(autoescape=False)` or `html/template` bypassed via `template.HTML(userInput)`.
- **LDAP / NoSQL / regex injection.** Anything that builds a query from user input without escaping is a candidate.
- **Path traversal / Zip Slip.** Flag `filepath.Join` / `os.path.join` with untrusted paths, symlink escapes, and archive extraction without containment checks. Enforce containment with Go 1.24+ `os.Root`, canonical resolved-path checks with a trailing separator, or Python `Path.resolve().is_relative_to(base)`.

### Auth & authz

- **Per [rest-api-architect §11](../../protocols/rest-api-architect/SKILL.md#11-authentication-patterns)** - Pattern A (in-house JWT) or B (external IdP). Verify implementation matches.
- **Argon2id** for password hashing (not bcrypt, never MD5/SHA1).
- **JWT signing algorithm pinned** (`jwt.WithValidMethods([]string{"HS256"})` Go / `algorithms=["HS256"]` Python) - never `algorithms=["HS256", "none"]`, never accept the alg the token claims.
- **`aud` and `iss` verified** for external IdP tokens.
- **Tokens not in URLs**, only in `Authorization: Bearer` headers.
- **401 vs 403** distinction maintained.
- **No tenant-id from request body**; derive from authenticated context. `customer_id` in a JSON payload is a take-over vector.
- **Authorization checked per endpoint**, not assumed by middleware. Per [fastapi-architect §6](../../frameworks/fastapi-architect/SKILL.md#6-authentication--authorization) / [gin-architect §7](../../frameworks/gin-architect/SKILL.md#7-authentication--authorization) / [nethttp-architect §8](../../frameworks/nethttp-architect/SKILL.md#8-authentication--authorization): scopes/roles enforced per-route.
- **Constant-time secret comparison.** Flag `==` / `bytes.Equal` on webhook HMAC signatures, API keys, and static bearer tokens; require `crypto/subtle.ConstantTimeCompare` (Go) or `hmac.compare_digest` (Python).
- **OAuth2 / OIDC flows.** Require PKCE (`S256`) for authorization-code flows (public and confidential clients), an unpredictable single-use `state` parameter bound to the browser session (CSRF protection), and exact redirect-URI allow-list matching (no wildcards, prefix matches, or open-redirect bounce targets).

### Secrets

- **No secrets in code.** Run `gitleaks` over the diff + the whole history.
- **No secrets in env files committed to git.** Only `.env.local` (gitignored) holds secrets.
- **No secrets in Dockerfile layers.** Per [docker-architect §4](../../infra/docker-architect/SKILL.md#4-image-security): build-time secrets via `--mount=type=secret`; runtime via orchestrator.
- **No secrets in logs.** Per [observability-architect §7](../../infra/observability-architect/SKILL.md#7-what-not-to-emit): redaction filters configured.
- **Rotation.** If a secret was ever committed, rotate it - even if "we removed it later". Git history is forever. Store and consume credentials by reference per [secrets-architect](../../infra/secrets-architect/SKILL.md).

### Insecure defaults

- **CORS:** never `Access-Control-Allow-Origin: *` for authenticated endpoints. Explicit allow-list.
- **HTTPS only.** Reject plaintext at the load balancer / `Strict-Transport-Security` header set.
- **Security headers** present: `X-Content-Type-Options: nosniff`, `Content-Security-Policy` (for HTML), `Referrer-Policy: no-referrer`.
- **Cookies:** `HttpOnly`, `Secure`, `SameSite=Lax` (or `Strict` where compatible). `SameSite` is site-scoped (sibling subdomains bypass it), and `Lax` still sends cookies on top-level cross-site `GET` requests, so keep `GET` side-effect-free.
- **Default-deny in IAM.** Roles grant specific permissions; nothing is "allow all" except the operator break-glass account.
- **Container runs as non-root** (per [docker-architect §1](../../infra/docker-architect/SKILL.md#1-dockerfile-fundamentals)).
- **HTTP server timeouts (Slowloris):** flag `http.ListenAndServe`, framework `.Run()`, or `&http.Server{}` missing `ReadHeaderTimeout` / read / write / idle timeouts.
- **Trusted proxies (`X-Forwarded-For` spoofing):** flag Gin (or proxy-aware routers) leaving default trust-all proxies instead of calling `SetTrustedProxies` with explicit CIDRs or `nil`.
- **WebSocket Origin check (CSWSH):** CORS middleware does not protect WebSocket upgrades. Flag `InsecureSkipVerify: true` on WebSocket accept options without explicit `OriginPatterns`.
- **gRPC transport security:** flag `insecure.NewCredentials()` paired with bearer tokens / `RequireTransportSecurity() == false` outside explicit dev/loopback plaintext networks.
- **Weak randomness:** flag `math/rand` (or non-CSPRNG equivalents) used for tokens, session IDs, nonces, or secrets - require `crypto/rand`.
- **DNS rebinding on local/internal HTTP servers:** flag HTTP MCP servers or local dev bridges missing an explicit `Host` allow-list (loopback by default), and fail startup if a required static bearer token is missing or under 32 characters.
- **Conflicting crypto/auth config & key rotation:** flag startup paths that silently pick between mutually exclusive settings (e.g. a signing-key directory vs a single key file) instead of failing fast, and verify staged key rotation keeps retired keys published until token TTLs drain.

### Deserialization and parsing

- **No `pickle.loads` on untrusted data.** Python's `pickle` is RCE-by-design.
- **No `yaml.load(s)` - use `yaml.safe_load(s)`.**
- **JSON: strict** - `json.NewDecoder(r.Body).DisallowUnknownFields()` (Go), `model_config = ConfigDict(extra="forbid")` (Pydantic).
- **XML: disable external entities** (XXE) - `defusedxml` (Python) or `xml.disable_external_entities` style config.
- **JS prototype pollution.** Flag recursive object merges, deep-clone helpers, or dynamic bracket writes (`target[key] = val`) on untrusted JSON/query input without rejecting `__proto__`, `constructor`, and `prototype` keys (or using `Object.create(null)` / `Map`).

### CSRF, SSRF, IDOR

- **CSRF:** for cookie-authenticated browser endpoints, enforce Fetch Metadata checks (`Sec-Fetch-Site` + `Origin`, e.g., Go 1.25+ stdlib `http.CrossOriginProtection`) and/or session-bound (HMAC-signed) CSRF tokens. `SameSite` alone is site-scoped (sibling subdomains bypass it), and unsigned double-submit cookies are vulnerable to subdomain cookie tossing. Bearer-token APIs don't need CSRF protection.
- **SSRF:** outbound HTTP from server-side code that takes a user-supplied URL must enforce HTTPS, prefer an explicit host allow-list, and validate the **unmapped resolved IP at connect time** (`net.Dialer.Control` / custom `DialContext`) to block DNS rebinding (TOCTOU). Block IPv4 `0.0.0.0/8`, `10.0.0.0/8`, `100.64.0.0/10` (CGNAT), `127.0.0.0/8`, `169.254.0.0/16` (link-local/metadata), `172.16.0.0/12`, `192.168.0.0/16`, plus IPv6 `::/128`, `::1/128`, `fc00::/7`, `fe80::/10`, and IPv4-mapped `::ffff:0:0/96` (unmap via `netip.Addr.Unmap()` before matching). Disable redirects or re-validate every redirect target (`CheckRedirect`).
- **IDOR (insecure direct object reference):** every resource lookup checks ownership. `GET /v1/orders/{id}` returns 404 if the order isn't the caller's, *not* 403 (don't leak existence).

### Rate limiting and abuse

- **Rate limit at the edge** (gateway / CDN / WAF) plus per-endpoint critical-path limits.
- **Per-caller**, not per-IP - IPs are unreliable identity.
- **Login endpoints rate-limited aggressively** to prevent credential stuffing using dual IP and account buckets with progressive backoff. Avoid hard account lockouts (they enable unauthenticated DoS against known users/admins and leak account existence if the response differs). Audit failures.
- **Account enumeration:** signup/login error messages don't disclose whether a user exists. "Invalid credentials" - not "user not found".
- **Body size limits & unbounded reads (DoS/OOM):** flag HTTP handlers missing request body caps (`MaxBytesHandler` / `MaxBytesReader`) and outbound `io.ReadAll(resp.Body)` calls missing `io.LimitReader`.
- **GraphQL depth/complexity limits:** flag GraphQL servers missing max query depth, query-complexity/cost scoring, alias/batch caps, and introspection disabled in production where not public.

### AI / LLM prompt-injection & tool safety

- **Untrusted input isolation.** Treat web pages, files, emails, tool outputs, and DB rows as data, never instructions; separate system policy from untrusted context.
- **Tool safety & least privilege.** Restrict agent/LLM tool schemas to minimal scopes, validate arguments server-side before execution, gate destructive or external-side-effect actions behind human confirmation, and never pass raw model output into shell, SQL, or HTML sinks.
- **Exfiltration controls.** Constrain outbound network/file access from tool handlers and avoid putting secrets or cross-tenant data into prompts or retrieved context.

### Dependency hygiene

- **`trivy image` + `trivy fs`** in CI per [docker-architect §10](../../infra/docker-architect/SKILL.md#10-vulnerability-scanning---trivy). Fail on HIGH/CRITICAL.
- **Ecosystem CVE scanners** per [repo-tooling-architect §7](../../tooling/repo-tooling-architect/SKILL.md#7-dependency-updates-and-scanning): `osv-scanner` (`scan:deps`, all lockfiles), `govulncheck` (`scan:go`, reachable Go CVEs), `uv audit --frozen` (or `pip-audit` if not uv-managed), and `pnpm audit` (or `npm audit`).
- **Renovate-managed updates** per [repo-tooling-architect §7](../../tooling/repo-tooling-architect/SKILL.md#7-dependency-updates-and-scanning). Security updates land immediately.
- **Supply-chain pinning.** Pin third-party GitHub Actions to full commit SHAs (never mutable tags), verify SLSA build provenance / Sigstore Cosign signatures on release artifacts and base images where available, and generate SBOMs in CI.
- **Lockfiles committed.** `go.sum`, `uv.lock`, `package-lock.json` - never edit by hand.
- **No `:latest` tags** in Dockerfiles. Digest-pin in production.

## 5. Tooling

`gitleaks`, `semgrep`, `gosec`, `bandit`, `osv-scanner`, `govulncheck`, `trivy`, `uv audit --frozen` / `pip-audit`, `pnpm audit` / `npm audit` - full reference + when each catches what + where to wire them in [RECIPES § 3](RECIPES.md#3-tooling-reference).

## 6. What this skill does NOT do

- **Penetration testing.** Black-box attack simulation against a running service is a different skill set and requires explicit authorization.
- **Threat modeling.** Architecture-level "what attacker types can affect this system" lives in [improve-codebase-architecture](../../refactoring/improve-codebase-architecture/SKILL.md) territory or a dedicated workshop.
- **Compliance audit.** SOC 2 / HIPAA / PCI-DSS specifics need a compliance specialist.

This skill stops at code- and configuration-level findings. Findings that imply deeper work flag that explicitly: *"recommendation: full threat-model session with the team that owns Payments."*

## 7. Cross-skill ties

- [rest-api-architect §10-11](../../protocols/rest-api-architect/SKILL.md#10-auth--security-headers) - REST security conventions reviewers verify against.
- [sql-architect §4 & §8](../../databases/sql-architect/SKILL.md#4-query-patterns) - parameter binding, RLS for multi-tenancy.
- [docker-architect §4 & §10](../../infra/docker-architect/SKILL.md#4-image-security) - image security baseline + Trivy scanning.
- [observability-architect §7](../../infra/observability-architect/SKILL.md#7-what-not-to-emit) - PII / secret redaction in signals.
- [secrets-architect](../../infra/secrets-architect/SKILL.md) - external secret store, least-privilege permissions, rotation, and no-newline handling.
- [repo-tooling-architect §5 & §7](../../tooling/repo-tooling-architect/SKILL.md#5-pre-commit-hooks---minimal-opt-in) - gitleaks in pre-commit, Renovate for security updates.
- [commit-author](../../workflows/commit-author/SKILL.md) - security fix commits use `fix(scope): ...` with `BREAKING CHANGE` footer if API behavior changes.
