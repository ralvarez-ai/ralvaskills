# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| python | 3.14 | Language |
| pydantic | 2.13 | Boundary validation (API in/out, config) |
| pydantic-settings | 2.14 | Env + file layered config via Pydantic |
| fastapi | 0.136 | Async web framework |
| uvicorn | 0.47 | ASGI server |
| httpx | 0.28 | Async HTTP client |
| pytest | 9.2.0 | Test runner - replaces `unittest` entirely |
| pytest-asyncio | 1.5.0 | Async test support |
| testcontainers | 4.14 | Docker-backed integration tests (real Postgres/Redis/Kafka/etc.) |
| mypy | 2.1 | Static type checking - `--strict` baseline |
| ruff | 0.15 | Lint + format - replaces black / isort / flake8 / pyupgrade |
| uv | 0.14.0 | Environment + packaging - replaces pip / virtualenv / pyenv |
| typer | 0.25 | CLI framework |
| psycopg | 3.3 | Postgres driver (`psycopg[pool]`, `AsyncConnectionPool`, `psycopg.sql`) - sync + async, used with `importlib.resources` for `.sql` files |
| alembic | 1.18 | Database migrations - works with raw SQL (no SQLAlchemy ORM required) |
| dulwich | 1.2 | Pure-Python Git metadata/trees without shelling out to `git` |

## Notes

- **No ORM by default.** Recommended data-access pattern is `psycopg 3` + raw SQL in `.sql` files loaded via `importlib.resources`. SQLAlchemy 2.x (Core or ORM) is acceptable when multi-DB abstraction or complex query composition justifies it - record the choice in an ADR.
- **No `unittest`.** Standardize on `pytest 9`. `unittest`-style assertions are an anti-pattern in new code.
- **Free-threaded builds (PEP 703).** Design hot paths to avoid shared mutable state regardless of GIL presence - code should run correctly on both standard and free-threaded interpreters.
- **No task queue pinned.** Neither `arq` nor `celery` is canonical right now - add when a real use case appears.

_Last reviewed: 2027-01-01_
_Skill version at last review: 1.10.1_
