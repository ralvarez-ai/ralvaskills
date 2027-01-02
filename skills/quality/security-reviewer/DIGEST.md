# Security Reviewer (digest)

Cross-language code and configuration security review: injection, authz, secrets, insecure defaults, deserialization, CSRF/SSRF/IDOR, dependency vulns. Not a penetration test.

## Always-on rules
- Two passes: tools (gitleaks, semgrep, gosec, bandit, osv-scanner, govulncheck, trivy, uv/pip-audit, pnpm/npm audit), then read the diff.
- Parameterize SQL; list-form subprocess args. Guard path traversal/Zip Slip (`os.Root` in Go 1.24+, `Path.resolve().is_relative_to(base)` in Python).
- Argon2id passwords; pin JWT alg; verify `aud`/`iss`. OAuth2: PKCE (`S256`), session-bound `state`, exact `redirect_uri`. Constant-time compare for HMACs/API keys/bearer tokens (`subtle.ConstantTimeCompare` / `hmac.compare_digest`).
- Derive tenant/customer id from auth context, never request body. Check authz per endpoint.
- No secrets in code, committed env files, Docker layers, or logs; rotate any ever committed.
- Strict parsing: `yaml.safe_load`, strict JSON decoding, XXE off. Block JS prototype pollution (`__proto__`, `constructor`, `prototype`).
- Check ownership on every lookup; return 404, not 403, for another caller's resource.
- SSRF: HTTPS, allow-list, validate unmapped IP at connect time (block `0.0.0.0/8`, `10/8`, `100.64/10`, `127/8`, `169.254/16`, `172.16/12`, `192.168/16`, `::/128`, `::1`, `fc00::/7`, `fe80::/10`, `::ffff:0:0/96`), disable/re-validate redirects.
- CSRF (cookie auth): Fetch Metadata (`Sec-Fetch-Site` + `Origin`, Go `http.CrossOriginProtection`) or session-bound tokens; `SameSite` is site-scoped.
- `/login`: dual account + IP rate limits with backoff (no hard lockout); generic "Invalid credentials".
- Rate-limit per caller, not IP. Cap inbound bodies (`MaxBytesHandler`), outbound reads (`io.LimitReader`), and GraphQL depth/complexity.
- Supply chain: SHA-pin 3rd-party GH Actions, verify SLSA/Sigstore provenance. AI/LLM: isolate untrusted data from instructions, validate tool args, gate destructive tools.
- Verify `ReadHeaderTimeout`, explicit trusted proxies, WebSocket `OriginPatterns`, gRPC TLS (`RequireTransportSecurity() == true`), local HTTP `Host` allow-lists (>=32-char bearer tokens), failing fast on conflicting key config (drain retired keys on rotation), and `crypto/rand`.
- Report findings as Critical/High/Medium/Low/Info with file:line, evidence, fix, and one-sentence summary.

## Hard constraints
- Never put tokens in URLs. Use `Authorization: Bearer` only.
- Never use `Access-Control-Allow-Origin: *` on authenticated endpoints.
- Never `pickle.loads` untrusted data. Never `yaml.load`; use `yaml.safe_load`.
- Never accept the algorithm a token claims; never allow `none`.
- Never use `:latest` tags in Dockerfiles. Never hand-edit lockfiles.
- Flag deeper work (threat model, compliance audit, pentest) explicitly; do not claim it is covered.

Invoke the full skill when: the user asks for a security review or audit, before release of a service touching auth, payments, PII or external integration, after dependency updates with security advisories, or for a new endpoint, auth flow or SQL query.

Full guide: invoke the security-reviewer skill.
