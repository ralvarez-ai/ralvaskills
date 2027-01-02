# MCP Authorization (OAuth 2.1 + RFC 8707 + RFC 9207)

Companion to [SKILL.md §9](SKILL.md#9-authorization---oauth-21--rfc-8707). For generic JWT/JWKS verification, `aud`/`iss` discipline, key rotation, and per-endpoint authorization placement, see [rest-api-architect AUTH_PATTERNS.md](../rest-api-architect/AUTH_PATTERNS.md) instead of duplicating those rules here.

Remote MCP servers are OAuth 2.1 **resource servers**. Implementation skeletons live in [RECIPES.md](RECIPES.md#8-oauth-21-remote-server) (discovery JSON + pseudocode), [RECIPES_PY.md](RECIPES_PY.md#oauth-21-middleware---python), and [RECIPES_GO.md](RECIPES_GO.md#oauth-21-verifier---go).

## MCP-specific OAuth 2.1 requirements

- **Discovery via Protected Resource Metadata (RFC 9728):** host `/.well-known/oauth-protected-resource` listing the authorization server(s) you accept tokens from. Clients fetch this to bootstrap.
- **Resource indicators are MANDATORY (RFC 8707):** the client MUST include `resource=<your MCP server's canonical URI>` in both `/authorize` and `/token` requests. The server MUST reject tokens whose `aud` claim doesn't match. This is the only thing stopping a malicious MCP server from re-using a stolen token elsewhere.
- **PKCE is mandatory.** OAuth 2.1 deprecates the implicit and ROPC flows; remote MCP servers MUST require Authorization Code + PKCE.
- **Issuer validation is required (RFC 9207, [SEP-2468](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2468), spec 2026-07-28):** authorization servers return `iss` on the authorization response, and clients MUST validate it before redeeming a code. Closes an AS-mix-up attack where a code minted by one authorization server gets redeemed against another.
- **Client credentials are bound to the issuer that minted them ([SEP-2352](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2352))** - no reusing a registered client across authorization servers.
- **Dynamic Client Registration (RFC 7591) is deprecated** in favor of **Client ID Metadata Documents (CIMD)** as of spec 2026-07-28. DCR keeps working for backward compatibility but is scheduled for removal - don't build new onboarding flows on it; point new servers at CIMD. If you still support DCR, set `application_type` on registration ([SEP-837](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/837)) so authorization servers stop rejecting `localhost` redirects from desktop/CLI clients.
- **Bearer tokens in `Authorization: Bearer <token>` header on every request** - there's no `Mcp-Session-Id` to conflate this with anymore; auth is the only per-request credential.
- **Local/internal bearer-token HTTP servers (without OAuth):** load the token from a secret file, fail startup if missing or shorter than 32 characters, enforce an explicit `Host` allow-list (loopback by default) against DNS rebinding, and refuse host-filesystem path parameters over HTTP.
- **Local stdio servers:** no auth - the client spawns the process and trusts it. Don't bolt OAuth onto stdio.
- **JWT/JWKS verification (`aud`, `iss`, cached JWKS, per-endpoint scopes):** follow [rest-api-architect AUTH_PATTERNS.md](../rest-api-architect/AUTH_PATTERNS.md).
