# Alternative Engines - MySQL & SQLite

Notes for engines other than the PostgreSQL primary. Load this reference when targeting MySQL 9 or SQLite 3.53. Patterns in the main `SKILL.md` apply unchanged unless called out here.

## MySQL 9

- **Charset:** `utf8mb4` with `utf8mb4_0900_ai_ci` collation. **Never** legacy `utf8` (which is 3-byte and rejects emojis).
- **Storage engine:** InnoDB only. Other engines lose transactional integrity.
- **Primary keys:** no `BIGSERIAL` - use `BIGINT UNSIGNED AUTO_INCREMENT`. For UUID v7 keys, store as `BINARY(16)` and generate in application code (no native `uuidv7()` equivalent).
- **JSON:** native JSON type exists, but JSONB-style indexing is weaker than PostgreSQL. Use **generated columns + secondary index** when you need to query into JSON paths.
- **Time zones:** `TIMESTAMP` stays 32-bit in MySQL 9 and overflows at `2038-01-19 03:14:07 UTC` - future expirations or long contracts fail in strict mode. Prefer `DATETIME(6)` (or `DATETIME(3)`) storing UTC explicitly, with timezone conversion in application code; reserve `TIMESTAMP` only for past/near-term columns that need automatic connection-TZ conversion.
- **CTEs and window functions** are supported in MySQL 8+; no compatibility concern in MySQL 9.
- **Index naming:** `idx_<cols>`; unique `uniq_<cols>`. Index names are scoped per-table in MySQL (not per-schema like Postgres), so the table name is redundant - omit it.

## SQLite 3.53

- **Primary keys:** `INTEGER PRIMARY KEY` becomes the rowid alias - fastest, but you lose UUID v7 benefits (URL non-enumerability, distributed generation). Use `TEXT PRIMARY KEY` with app-generated UUID v7 when those matter.
- **No native enum types** and **no row-level security** - enforce via `CHECK` constraints and application code.
- **JSON1 extension** is built-in (`json_extract`, `->`, `->>`). Indexing via generated columns.
- **Concurrency:** single-writer at a time (database-level lock). Fine for embedded / single-process use; not for multi-writer servers.
- **WAL mode + busy timeout:** enable `PRAGMA journal_mode = WAL;` for concurrent reads alongside one writer, and set `PRAGMA busy_timeout = 5000;` per connection (the default `0` ms fails immediately with `SQLITE_BUSY` on write contention).
- **Foreign keys:** off by default. Enable per-connection with `PRAGMA foreign_keys = ON;` or in the application's connection setup.
- **Index naming:** `idx_<table>_<cols>`; unique `uniq_<table>_<cols>`. Index names are scoped per-database like Postgres, so keep the table name to avoid collisions.
