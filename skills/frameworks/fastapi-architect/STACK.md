# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| python | 3.14 | Language |
| fastapi | 0.136 | Web framework |
| uvicorn | 0.47 | ASGI server (prod: `--workers N --proxy-headers --forwarded-allow-ips <cidr> --timeout-graceful-shutdown 30`) |
| pydantic | 2.13 | Request / response models, validation |
| pydantic-settings | 2.14 | Layered settings (env + file) |
| psycopg | 3.3 | Postgres driver - see [sql-architect](../../databases/sql-architect/STACK.md) |
| psycopg-pool | 3.3 | Async connection pool (`AsyncConnectionPool(..., open=False)` + `await pool.open()`) |
| httpx | 0.28 | Async outbound HTTP client (in `lifespan`) |
| pyjwt | 2.12 | JWT issuance + verification (auth pattern A) |
| argon2-cffi | 25.1 | Password hashing - Argon2id, OWASP default |
| python-multipart | 0.0 | OAuth2 password-flow form parsing |
| pytest | 9.0 | Test runner |
| pytest-asyncio | 1.3 | Async test support |
| asgi-lifespan | 2.1 | Runs FastAPI `lifespan` in `httpx.ASGITransport` async tests |

## Notes

- **Inherits the `python-architect` stack.** This file pins what is *specific* or *additionally required* for FastAPI services. For language/tooling pins (`mypy`, `ruff`, `uv`, etc.), see [python-architect/STACK.md](../../languages/python-architect/STACK.md).
- **No ORM by default.** Data access goes through `psycopg 3` + `.sql` files via `importlib.resources` - see [sql-architect](../../databases/sql-architect/SKILL.md).
- **Auth library choice depends on the pattern** ([§6](SKILL.md)):
  - Pattern A (in-house OAuth2 + JWT): `pyjwt` + `argon2-cffi` + `python-multipart`
  - Pattern B (external IdP): only `pyjwt` for JWKS verification; password / multipart not needed
- **Rate limiting / DOS protection:** add `slowapi` (0.1.9) or front with a gateway. Not pinned here because it's deployment-shape-dependent.

_Last reviewed: 2026-05-20_
_Skill version at last review: 1.0.0_
