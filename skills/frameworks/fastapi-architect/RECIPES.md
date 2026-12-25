# FastAPI Recipes

Reference implementations for the patterns in [SKILL.md](SKILL.md).

## Project structure

```
src/myapp/
├── main.py                  # FastAPI instance, router includes, lifespan
├── config.py                # Settings via pydantic-settings
├── deps.py                  # shared dependencies (DB pool, auth, etc.)
├── errors.py                # RFC 9457 problem-details exception handlers
├── users/
│   ├── __init__.py
│   ├── router.py            # APIRouter, endpoints, response models
│   ├── service.py           # business logic (no HTTP, no SQL)
│   ├── repo.py              # data access (psycopg + queries/*.sql)
│   ├── schemas.py           # Pydantic request / response models
│   └── queries/
│       ├── get_user_by_id.sql
│       └── insert_user.sql
├── orders/
└── tests/
```

## Pydantic schemas - three shapes per resource

```python
class UserCreate(BaseModel):          # request body for POST
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: SecretStr

class UserUpdate(BaseModel):          # request body for PATCH (partial)
    model_config = ConfigDict(extra="forbid")
    email: EmailStr | None = None

# In the handler, separate omitted vs explicit null via model_fields_set / exclude_unset:
# patch = payload.model_dump(exclude_unset=True)
# if "email" in payload.model_fields_set: ...  # True even when email is None

class UserResponse(BaseModel):        # response body
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    email: EmailStr
    created_at: datetime
```

## Dependency type aliases

```python
DB = Annotated[AsyncConnection, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]

@router.get("/me")
async def me(user: CurrentUser) -> UserResponse: ...
```

## Lifespan & settings

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="MYAPP_")
    db_dsn: PostgresDsn
    jwt_secret: SecretStr | None = None      # Pattern A (HS256)
    jwt_public_key: str | None = None        # Pattern A/B (RS256)
    jwt_issuer: str
    jwt_audience: str
    jwt_alg: Literal["HS256", "RS256"] = "HS256"

@lru_cache
def get_settings() -> Settings: return Settings()

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    async with psycopg_pool.AsyncConnectionPool(str(settings.db_dsn), open=False) as pool:
        await pool.open()  # open=False + await pool.open() avoids RuntimeWarning in psycopg-pool 3.2/3.3+
        app.state.db_pool = pool
        async with httpx.AsyncClient(timeout=10) as client:
            app.state.http = client
            yield

app = FastAPI(lifespan=lifespan)
```

## Auth - Pattern A (in-house OAuth2 + JWT)

```python
oauth2 = OAuth2PasswordBearer(tokenUrl="/v1/auth/login")

def _verify_key(settings: Settings) -> str:
    if settings.jwt_alg == "RS256":
        if not settings.jwt_public_key:
            raise RuntimeError("jwt_public_key required for RS256")
        return settings.jwt_public_key
    if not settings.jwt_secret:
        raise RuntimeError("jwt_secret required for HS256")
    return settings.jwt_secret.get_secret_value()

async def get_current_user(
    token: Annotated[str, Depends(oauth2)],
    settings: Annotated[Settings, Depends(get_settings)],
    db: DB,
) -> User:
    try:
        payload = jwt.decode(
            token,
            _verify_key(settings),
            algorithms=[settings.jwt_alg],
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
            options={"require": ["exp", "sub", "iat"]},
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return await load_user(db, payload["sub"])

CurrentUser = Annotated[User, Depends(get_current_user)]
```

**Pattern B - external IdP**: cache a `PyJWKClient` instance and call `await asyncio.to_thread(jwks.get_signing_key_from_jwt, token)` (never call blocking `urllib` I/O directly inside `async def`), or fetch JWKS asynchronously via `app.state.http` (`httpx.AsyncClient`) with a TTL cache and refresh-once on `kid` miss. Always verify `aud`, `iss`, and required claims.

## Authorization per route

```python
def require_scope(scope: str):
    async def _checker(user: CurrentUser):
        if scope not in user.scopes:
            raise HTTPException(403)
    return _checker

@router.delete("/users/{id}", dependencies=[Depends(require_scope("users:delete"))])
async def delete_user(...): ...
```

## RFC 9457 problem-details handler

```python
class FieldError(BaseModel):
    field: str
    code: str
    message: str

class Problem(BaseModel):
    type: str = "about:blank"
    title: str
    status: int
    detail: str | None = None
    instance: str | None = None
    correlation_id: str | None = None
    errors: list[FieldError] | None = None

def _problem_response(req: Request, problem: Problem, headers: dict[str, str] | None = None) -> JSONResponse:
    problem.instance = req.url.path  # omit query string to avoid leaking PII
    problem.correlation_id = getattr(req.state, "request_id", None)
    return JSONResponse(
        status_code=problem.status,
        content=problem.model_dump(exclude_none=True),
        headers=headers,
        media_type="application/problem+json",
    )

@app.exception_handler(DomainError)
async def domain_error_handler(req: Request, exc: DomainError):
    return _problem_response(req, Problem(
        type=f"https://errors.myapp.io/{exc.code}",
        title=exc.title, status=exc.status, detail=exc.public_detail,
    ))

@app.exception_handler(RequestValidationError)
async def validation_error_handler(req: Request, exc: RequestValidationError):
    errors = [
        FieldError(
            field=".".join(str(p) for p in err["loc"][1:]),
            code=err["type"],
            message=err["msg"],
        )
        for err in exc.errors()
    ]
    return _problem_response(req, Problem(
        type="https://errors.myapp.io/validation",
        title="Validation failed", status=422, errors=errors,
    ))

@app.exception_handler(StarletteHTTPException)
async def http_error_handler(req: Request, exc: StarletteHTTPException):
    return _problem_response(
        req,
        Problem(title=HTTPStatus(exc.status_code).phrase, status=exc.status_code, detail=str(exc.detail)),
        headers=dict(exc.headers) if exc.headers else None,
    )

@app.exception_handler(Exception)
async def unhandled_error_handler(req: Request, exc: Exception):
    logger.exception("unhandled error", extra={"correlation_id": getattr(req.state, "request_id", None)})
    return _problem_response(req, Problem(
        type="https://errors.myapp.io/internal",
        title="Internal Server Error", status=500, detail="An unexpected error occurred.",
    ))
```
