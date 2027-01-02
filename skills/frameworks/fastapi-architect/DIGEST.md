# FastAPI Architecture (digest)

FastAPI 0.136 on Python 3.14: feature layout, Pydantic v2 request/response split, lifespan DI, URL-prefix versioning, RFC 9457 errors.

## Always-on rules
- One folder per bounded context: router.py, service.py, repo.py, schemas.py, SQL files.
- router.py depends on service.py; never reaches into repo.py.
- service.py is pure Python with no FastAPI imports.
- schemas.py holds Pydantic models, never reused as ORM/DB rows; no ORM by default (psycopg + SQL).
- URL-prefix versioning: `/v1/...` via `APIRouter(prefix="/v1")`; deprecate by mounting `/v2` alongside.
- One APIRouter per feature; tags match feature folder names.
- Typed path params in the signature; `response_model` per route; explicit `status_code`.
- Three schemas per resource: Create, Update (PATCH partial; use `model_fields_set`/`exclude_unset=True`), Response.
- `extra="forbid"` on every request model; `SecretStr` for passwords/tokens.
- Pydantic v2: `@field_validator` per field, `@model_validator(mode="after")` cross-field.
- Shared state via `Depends` (no module globals); async deps for I/O; open/close pools in `lifespan` (`AsyncConnectionPool(..., open=False)` + `await pool.open()`).
- Auth: `OAuth2PasswordBearer` + `pyjwt` + `argon2-cffi`, or async/threaded JWKS (`asyncio.to_thread(PyJWKClient...)` or `httpx`); verify `aud`, `iss`, `exp`/`sub`/`iat`; send `WWW-Authenticate`.
- Authorization is route-level via `dependencies=[Depends(...)]`, not middleware.
- RFC 9457 handlers for domain, `RequestValidationError` (`422` `errors[]`), `StarletteHTTPException`, and fallback `Exception`; `exclude_none=True`; `req.url.path` as `instance`.
- Middleware is LIFO (last added = outermost); runtime order Request ID, Logging, Body Limit (`413`), CORS, GZip (`minimum_size=1000`). Use pure ASGI, not `BaseHTTPMiddleware`. Auth stays a dependency.
- Harden `uvicorn` with `--forwarded-allow-ips <cidr>` and `--timeout-graceful-shutdown 30`.
- `BackgroundTasks` only for fire-and-forget work tied to one response.
- Tests: `with TestClient(app):` or `ASGITransport` + `LifespanManager(app)`; override deps via `app.dependency_overrides`.
- Snapshot OpenAPI in CI; document non-default status codes via `responses={...}`.
- Routes are `async def` unless wrapping sync libs; run sync I/O via `asyncio.to_thread`. In dev, use `asyncio.get_running_loop()` inside `lifespan` (`set_debug(True)`, `slow_callback_duration = 0.1`) or `PYTHONASYNCIODEBUG=1`.
- Open DB pool once in lifespan; `response_model_exclude_unset=True` for large optional-heavy models.

## Hard constraints
- Never reuse one model for request and response.
- Never use `@app.on_event`, `asyncio.get_event_loop()` (Python 3.14), or `BaseHTTPMiddleware` for streaming.
- Never call `time.sleep`, `requests`, or blocking `PyJWKClient` directly inside `async def`.
- Never `psycopg.connect()` per request, mutate `/v1`, or leak `str(exc)`/stack traces in `detail`.
- Never let `HTTPException` and custom exceptions return different shapes.
- `BackgroundTasks` is not a queue; retryable/scheduled work goes to a real task queue.

Full guide: invoke the fastapi-architect skill.
