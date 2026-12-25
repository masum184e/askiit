---
name: async-repository-architect
description: Creates and maintains async SQLAlchemy 2.0 ORM data-access repositories in server/app/repositories/ and table definitions in server/app/db_models/. Use when writing CRUD queries, adding database filters, managing ORM relationships, or optimizing queries in the askiit backend.
---

# Async ORM Repository Architect

## Purpose
Encapsulates all database queries and transactions inside `server/app/repositories/` using typed SQLAlchemy 2.0 Async ORM (`select()`, `Mapped`, `mapped_column`, `selectinload`), keeping `app/services/`, `app/routers/`, and `app/agent/tools/` completely free of raw SQL.

## Architectural Rules
1. **Separate ORM Models from Pydantic Schemas**:
   - SQLAlchemy `DeclarativeBase` table classes live in `server/app/db_models/<entity>.py` (`<Entity>ORM`).
   - Pydantic v2 request/response schemas live in `server/app/models/<entity>.py` (`<Entity>Create`, `<Entity>Update`, `<Entity>Response`).
   - Repositories map ORM instances to Pydantic responses at the return boundary via `<Entity>Response.model_validate(orm_obj)`.
2. **Zero Raw SQL Strings**:
   - Use SQLAlchemy 2.0 `select()`, `.where()`, `.any()`, `or_()`, and `setattr()` mutations rather than `sqlalchemy.text(...)` or string-interpolated queries.
3. **Prevent Async Lazy-Load Errors (`MissingGreenlet`)**:
   - Async SQLAlchemy forbids implicit lazy loading on attribute access. Configure `lazy="selectin"` on all `relationship()` definitions in `app/db_models/` (or pass `.options(selectinload(...))` in `select()` statements) so properties like `student_rolls` resolve eagerly without extra round-trips.
4. **Session Injection & Clean Boundaries**:
   - Repositories accept `session: AsyncSession` in `__init__` and return `None` or `False` when records are not found. Never raise FastAPI `HTTPException` inside `app/repositories/`.

## Step-by-Step Workflow
1. **Define or Update ORM Table (`server/app/db_models/<entity>.py`)**:
   - Inherit from `Base` (`app.database.Base`) using SQLAlchemy 2.0 `Mapped[...]` annotations.
   - Define `relationship(..., cascade="all, delete-orphan", lazy="selectin")` and a `@property` helper (such as `student_rolls`) for junction tables so Pydantic `from_attributes=True` reads them directly.
   - Re-export the ORM class in `server/app/db_models/__init__.py`.
2. **Implement ORM Repository (`server/app/repositories/<entities>.py`)**:
   - Implement async `create`, `get_by_id` (or `get_by_roll`), `search`, `update`, and `delete` using `await self.session.scalar(stmt)` and `await self.session.scalars(stmt)`.
   - For updates, iterate over `payload.model_dump(exclude_unset=True)` and apply `setattr(orm_obj, field, value)` before `await self.session.commit()` and `await self.session.refresh(orm_obj)`.
3. **Export & Wire into Service Layer**:
   - Export `<Entity>Repository` in `server/app/repositories/__init__.py` and instantiate it inside `server/app/services/<entity>_service.py`.
4. **Verify Compilation**:
   - Run `cd server && python -c "import app.db_models, app.repositories; print('ORM & Repos OK')"` to verify mappings and relationships compile cleanly.