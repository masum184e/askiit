---
name: database
description: Defines async PostgreSQL, SQLAlchemy ORM model, session lifecycle, and Alembic migration conventions for the askiit FastAPI backend (server/app/db/). Use whenever creating, modifying, or debugging database tables, ORM models, sessions, or schema migrations.
---

# Database

## Purpose

Maintain a clean, async-first SQLAlchemy ORM layer in `server/app/db/` that stays synchronized with PostgreSQL schema definitions and keeps database connectivity isolated from business logic and HTTP routing.

## Owned Files

- `server/app/db/base.py` — Declarative `Base` class and shared column mixins (e.g., timestamps).
- `server/app/db/session.py` — Async engine (`asyncpg`), `async_sessionmaker`, and FastAPI `get_db()` dependency generator.
- `server/app/db/models/__init__.py` — Central export of all ORM models so Alembic autogenerate and metadata registration discover every table.
- `server/app/db/models/student.py` — `Student` ORM model.
- `server/app/db/models/achievement.py` — `Achievement` ORM model.
- `server/app/db/models/spl.py` — `SPL` (Software Project Lab) ORM model.
- `server/database.sql` & `server/data.sql` — Reference schema and seed data scripts.
- `server/alembic/` & `server/alembic.ini` *(when migrations are enabled)* — Versioned schema migrations.

## Dependencies

- **Depends on:**
  - `config` (`server/app/core/config.py`) for `DATABASE_URL` and environment flags.
  - `logging` (`server/app/logger.py`) for connection lifecycle and error logging.
- **Used by:** `repositories/`, `alembic/env.py`, and `main.py` (lifespan engine disposal).

## Rules & Conventions

### 1. Async Engine & Session Management (`app/db/session.py`)
- Use `sqlalchemy.ext.asyncio.create_async_engine` with the `postgresql+asyncpg://` driver.
- Set `expire_on_commit=False` on `async_sessionmaker` so ORM attributes remain accessible after `commit()` without triggering lazy-load errors in async contexts.
- Yield sessions via an async generator dependency (`get_db`) and handle rollback/close cleanly:

```python
from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.core.config import settings
from app.logger import get_logger

logger = get_logger(__name__)

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.ENVIRONMENT == "local",
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            logger.exception("Database session rolled back due to error")
            raise
        finally:
            await session.close()

```

### 2. Declarative Base (`app/db/base.py`)

* Define a single `DeclarativeBase` subclass in `app/db/base.py` using SQLAlchemy 2.0 style.
* Do not instantiate engines or sessions in `base.py` to avoid circular imports when Alembic imports `Base.metadata`.

```python
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

```

### 3. SQLAlchemy 2.0 ORM Model Conventions (`app/db/models/`)

* Use typed `Mapped[...]` annotations and `mapped_column(...)` instead of legacy `Column(...)` syntax where possible.
* Define explicit `__tablename__` values matching `server/database.sql` (plural snake_case, e.g., `students`, `achievements`, `spls`).
    * Always define foreign keys with explicit `ondelete` behavior (e.g., `CASCADE` or `SET NULL`) and back-populated relationships where bidirectional access is needed.
    * Never put Pydantic validation logic, FastAPI `HTTPException`, or raw SQL query strings inside model files.
    * Re-export **every** model from `server/app/db/models/__init__.py`.

```python
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

class Achievement(Base):
    __tablename__ = "achievements"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)

    student: Mapped["Student"] = relationship(back_populates="achievements")
```

### 4. Alembic Migrations & SQL Reference Files

* Keep `server/app/db/models/__init__.py` imported inside `alembic/env.py` so `target_metadata = Base.metadata` detects all models automatically.
* Whenever adding or altering a column, table, or constraint:
    1. Update the SQLAlchemy model in `server/app/db/models/`.
    2. Generate and review the Alembic revision (`alembic revision --autogenerate -m "..."`).
    3. Apply the migration (`alembic upgrade head`) and keep `server/database.sql` in sync if it is used for documentation or fresh setups.
* Never edit an already-applied migration file; always create a new incremental revision.

### 5. Connection Pool & Lifespan Safety

* Dispose of the engine cleanly during FastAPI shutdown (`await engine.dispose()`).
* Log pool startup/shutdown at `INFO` level and connection failures at `CRITICAL` level via `app.logger`.

## Anti-Patterns to Reject

* Returning SQLAlchemy ORM models directly from FastAPI routers without mapping them to Pydantic schemas (`app/schemas/`).

    * Running synchronous `create_engine` / `Session` inside `async def` FastAPI routes or agent tools.
    * Using implicit lazy loading (`relationship` without `selectinload`/`joinedload` in repositories), which raises `MissingGreenlet` in async SQLAlchemy.
    * Putting `SELECT` / `INSERT` / `UPDATE` queries inside `app/db/models/` or `app/services/`—all queries belong in `app/repositories/`.

* Hardcoding database URLs, usernames, or passwords instead of reading from `settings.DATABASE_URL`.
* Forgetting to export a new model in `server/app/db/models/__init__.py`.

## Verification Checklist

* [ ] `Base` lives in `server/app/db/base.py` with zero engine/session imports.
* [ ] `server/app/db/session.py` uses `create_async_engine`, `expire_on_commit=False`, and `pool_pre_ping=True`.
* [ ] All ORM models use SQLAlchemy 2.0 `Mapped` / `mapped_column` typing and match `server/database.sql` table/column names.
* [ ] Every model is imported and exported in `server/app/db/models/__init__.py`.
* [ ] Schema changes have a corresponding Alembic migration (or synced `database.sql` update).
* [ ] Logging uses `get_logger(__name__)` with no secrets or credentials logged.