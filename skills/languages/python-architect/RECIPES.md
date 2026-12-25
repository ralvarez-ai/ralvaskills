# Python Architect - Recipes

## Database access: SQL files + `importlib.resources` (§10)

```python
from dataclasses import dataclass
from importlib.resources import files

import psycopg
from psycopg.rows import TupleRow, class_row
from psycopg_pool import AsyncConnectionPool

GET_USER_BY_ID = files().joinpath("queries/get_user_by_id.sql").read_text(encoding="utf-8")


@dataclass(slots=True, frozen=True)
class User:
    id: int
    email: str


class UserRepo:
    def __init__(self, pool: AsyncConnectionPool[psycopg.AsyncConnection[TupleRow]]) -> None:
        self._pool = pool

    async def get_by_id(self, user_id: int) -> User | None:
        async with self._pool.connection() as conn:
            async with conn.cursor(row_factory=class_row(User)) as cur:
                await cur.execute(GET_USER_BY_ID, (user_id,))
                return await cur.fetchone()
```

Notes:
- Parameterless `files()` (Python 3.12+) avoids `__package__: str | None` failures under `mypy --strict`; pass `encoding="utf-8"` to satisfy `PLW1514`.
- Type `AsyncConnectionPool` and `AsyncConnection` with their row type (`TupleRow`) to satisfy `disallow_any_generics` under `mypy --strict`.
- For multi-repository transactions, pass a per-request `psycopg.AsyncConnection[TupleRow]` from a Unit of Work instead of acquiring a separate pooled connection per call.
- For dynamic table/column names, compose fragments with `psycopg.sql.SQL` and `psycopg.sql.Identifier` - never string interpolation.

Layout:

```
src/myapp/userrepo/
├── __init__.py
├── repo.py
└── queries/
    ├── get_user_by_id.sql
    ├── insert_user.sql
    └── list_users.sql
```
