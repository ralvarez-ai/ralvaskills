# Python Architecture Standards (digest)

Python 3.14: typing, immutable dataclasses, Protocol DI, asyncio, pytest 9, psycopg + `.sql`.

## Always-on rules
- Built-in generics (`list[str]`, `X | None`), `annotationlib.get_annotations()`, `NewType` IDs, `Literal`, `TypedDict`, `Enum` (`StrEnum`/`IntEnum` only for interop), `typing.override`.
- Generators/`itertools` for large or cursor streams; `list[T]` for small bounded sets.
- `@dataclass(slots=True, frozen=True)` for DTOs/values (`order=True` when comparable); Pydantic at boundaries only; typed models over `dict[str, Any]`/tuples.
- `typing.Protocol` where consumed; `__init__` DI (no globals); `contextvars` only when unavoidable.
- `asyncio.to_thread()` for sync/CPU work, `TaskGroup` + `except*` over `gather`, keep strong refs for `create_task()`, `asyncio.timeout()`, re-raise `CancelledError`, share one lifespan `httpx.AsyncClient`, `concurrent.interpreters` for CPU parallelism.
- `pathlib.Path`, `importlib.resources.files()` (`encoding="utf-8"`), stdlib/libs over `subprocess` (`dulwich`, `psycopg`, `/proc/net`), 3-group imports, minimal `__init__.py` with `__all__`.
- Module base exception, `raise ... from err`, no `return`/`break`/`continue` in `finally`. Default DB: psycopg 3 (`AsyncConnectionPool` / per-request UoW, `psycopg.sql`) + `.sql` files + alembic.
- Tooling: `uv` (`uv_build`, `py.typed`, explicit container `requires-python`), `ruff`, `prek`, `polars`, pytest 9 + `pytest-asyncio`, `mypy --strict`; separate CI gates (`ruff check`, `ruff format --check`, `mypy`).

## Hard constraints
- Never legacy `typing.List`/`Optional`, bare `except:` or swallowing `TaskGroup` errors, mutable defaults, blocking event loops, or instantiating clients inside classes.
- Never `__file__`-relative asset paths, `unittest`, SQL string concat, auto-fixing `ERA`/`F401`/`F841`, or blanket `ignore_missing_imports`.

Full guide: invoke the python-architect skill.
