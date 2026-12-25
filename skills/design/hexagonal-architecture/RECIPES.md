# Hexagonal Architecture Recipes

Reference implementations of the ports & adapters pattern from [SKILL.md](SKILL.md). Imports flow inward: adapter → domain, never the reverse.

## Go example

```go
// internal/users/user.go - domain (no imports outside stdlib)
package users

import "errors"

var (
    ErrInactive = errors.New("user is inactive")
    ErrNotFound = errors.New("user not found")
    ErrConflict = errors.New("user conflict")
)

type User struct {
    ID    UserID
    Email Email
    State State
}

func (u *User) ChangeEmail(new Email) error {
    if u.State != Active {
        return ErrInactive
    }
    u.Email = new
    return nil
}

// internal/users/repo.go - ports (interfaces declared by the consumer)
package users

import "context"

type Repo interface {
    FindByID(ctx context.Context, id UserID) (*User, error)
    Save(ctx context.Context, u *User) error
}

type OutboxRepo interface {
    Insert(ctx context.Context, evt EmailChanged) error
}

// TxManager coordinates atomic writes across multiple ports without leaking DB tx types.
type TxManager interface {
    WithinTx(ctx context.Context, fn func(ctx context.Context) error) error
}

// internal/users/service.go - application service (depends on ports)
package users

import "context"

type Service struct {
    repo   Repo
    outbox OutboxRepo
    tx     TxManager
}

func (s *Service) ChangeUserEmail(ctx context.Context, id UserID, email Email) error {
    return s.tx.WithinTx(ctx, func(ctx context.Context) error {
        u, err := s.repo.FindByID(ctx, id)
        if err != nil { return err }
        if err := u.ChangeEmail(email); err != nil { return err }
        if err := s.repo.Save(ctx, u); err != nil { return err }
        return s.outbox.Insert(ctx, EmailChanged{UserID: u.ID, Email: u.Email})
    })
}

// internal/users/postgres/repo.go - adapter (implements the ports; queries via sqlc default or sqlx + //go:embed fallback)
package postgres

import (
    "context"
    "database/sql"
    "errors"

    "github.com/acme/myapp/internal/users"
    "github.com/jackc/pgx/v5/pgconn"
)

type txKey struct{}

// Compile-time checks guarantee adapters satisfy the domain ports.
var (
    _ users.Repo      = (*Repo)(nil)
    _ users.TxManager = (*TxManager)(nil)
)

type TxManager struct{ db *sql.DB }

func (m *TxManager) WithinTx(ctx context.Context, fn func(ctx context.Context) error) error {
    tx, err := m.db.BeginTx(ctx, nil)
    if err != nil { return err }
    defer func() { _ = tx.Rollback() }()
    if err := fn(context.WithValue(ctx, txKey{}, tx)); err != nil { return err }
    return tx.Commit()
}

type Repo struct{ db *sql.DB }

// exec returns the active transaction from ctx when inside WithinTx, else the pool.
func (r *Repo) exec(ctx context.Context) interface {
    QueryRowContext(context.Context, string, ...any) *sql.Row
    ExecContext(context.Context, string, ...any) (sql.Result, error)
} {
    if tx, ok := ctx.Value(txKey{}).(*sql.Tx); ok {
        return tx
    }
    return r.db
}

func (r *Repo) FindByID(ctx context.Context, id users.UserID) (*users.User, error) {
    // ... query via r.exec(ctx) ...
    var err error
    if errors.Is(err, sql.ErrNoRows) {
        return nil, users.ErrNotFound
    }
    if err != nil { return nil, err }
    return nil, nil
}

func (r *Repo) Save(ctx context.Context, u *users.User) error {
    // ... upsert/update via r.exec(ctx) ...
    var err error
    var pgErr *pgconn.PgError
    if errors.As(err, &pgErr) && pgErr.Code == "23505" {
        return users.ErrConflict
    }
    return err
}
```

Imports flow: `postgres → users`, never the other direction.

## Python example

```python
# myapp/users/domain.py - domain (no framework imports)
from dataclasses import dataclass

class UserInactive(Exception): pass
class UserNotFound(Exception): pass
class UserConflict(Exception): pass

@dataclass(slots=True)
class User:
    id: "UserID"
    email: "Email"
    state: "State"

    def change_email(self, new: "Email") -> None:
        if self.state is not State.ACTIVE:
            raise UserInactive
        self.email = new

# myapp/users/ports.py - ports (Protocol)
from collections.abc import Awaitable, Callable
from typing import Protocol, TypeVar

T = TypeVar("T")

class UserRepo(Protocol):
    async def find_by_id(self, user_id: UserID) -> User: ...
    async def save(self, user: User) -> None: ...

class OutboxRepo(Protocol):
    async def insert(self, evt: EmailChanged) -> None: ...

class TxManager(Protocol):
    async def within_tx(self, fn: Callable[[], Awaitable[T]]) -> T: ...

# myapp/users/service.py - application service
class UserService:
    def __init__(self, repo: UserRepo, outbox: OutboxRepo, tx: TxManager) -> None:
        self._repo = repo
        self._outbox = outbox
        self._tx = tx

    async def change_user_email(self, user_id: UserID, email: Email) -> None:
        async def _op() -> None:
            user = await self._repo.find_by_id(user_id)
            user.change_email(email)
            await self._repo.save(user)
            await self._outbox.insert(EmailChanged(user_id=user.id, email=user.email))

        await self._tx.within_tx(_op)

# myapp/users/adapters/postgres.py - adapters (satisfy domain Protocols structurally)
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from contextvars import ContextVar
from typing import TypeVar

import psycopg
import psycopg_pool
from psycopg import errors as pg_errors

from myapp.users.domain import User, UserConflict, UserNotFound

T = TypeVar("T")
_current_conn: ContextVar[psycopg.AsyncConnection | None] = ContextVar(
    "_current_conn", default=None
)

class PostgresTxManager:
    def __init__(self, pool: psycopg_pool.AsyncConnectionPool) -> None:
        self._pool = pool

    async def within_tx(self, fn: Callable[[], Awaitable[T]]) -> T:
        async with self._pool.connection() as conn, conn.transaction():
            token = _current_conn.set(conn)
            try:
                return await fn()
            finally:
                _current_conn.reset(token)

class PostgresUserRepo:
    def __init__(self, pool: psycopg_pool.AsyncConnectionPool) -> None:
        self._pool = pool

    @asynccontextmanager
    async def _conn(self) -> AsyncIterator[psycopg.AsyncConnection]:
        active = _current_conn.get()
        if active is not None:
            yield active
            return
        async with self._pool.connection() as conn:
            yield conn

    async def find_by_id(self, user_id: UserID) -> User:
        async with self._conn() as conn:
            row = await (await conn.execute("SELECT ...", (user_id,))).fetchone()
            if row is None:
                raise UserNotFound(user_id)
            return ...  # map row -> User

    async def save(self, user: User) -> None:
        try:
            async with self._conn() as conn:
                await conn.execute("UPDATE ...", ...)
        except pg_errors.UniqueViolation as exc:
            raise UserConflict(user.email) from exc
```

`adapters/postgres.py` imports `domain.py` and `ports.py`; the domain imports nothing in `adapters/`.
