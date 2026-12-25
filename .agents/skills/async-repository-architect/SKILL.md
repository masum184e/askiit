---
name: async-repository-architect
description: Creates and maintains async PostgreSQL data-access repositories in server/app/repositories/ using SQLAlchemy 2.0 AsyncSession and parameterized SQL. Use when writing CRUD queries, adding database filters, managing junction tables, or optimizing SQL in the askiit backend.
---

# Async Repository Architect

## Purpose
Encapsulates all SQL queries and database transactions inside `server/app/repositories/` so that business services (`app/services/`), HTTP routers (`app/routers/`), and LangGraph agent tools (`app/agent/tools/`) remain completely decoupled from raw SQL and database drivers.

## Architectural Rules
1. **Strict Layer Isolation**:
   - Files in `server/app/repositories/` may only import `sqlalchemy`, standard library modules, and schemas from `server/app/models/`.
   - Never import `app.services`, `app.routers`, `app.agent`, or FastAPI `HTTPException` inside a repository—return `None` or `False` when a record is missing and let `app/services/` raise domain exceptions.
2. **Session Injection Only**:
   - Every repository class (`<Entity>Repository`) must accept `session: AsyncSession` in `__init__` rather than opening global connections. This allows FastAPI request scopes and LangGraph tool invocations to share or mock transactions cleanly.
3. **100% Parameterized Queries**:
   - Always bind user inputs with `:param_name` via `sqlalchemy.text(...)`. Never interpolate user strings into SQL via f-strings.
   - Dynamic `UPDATE` clauses may only interpolate column names derived from `payload.model_dump(exclude_unset=True).keys()` (which are already validated against the Pydantic `*Update` schema), while binding all values via `:col`.
4. **Prevent N+1 Queries on Junction Tables**:
   - When querying one-to-many or many-to-many relations (such as `spl_members` or `achievement_recipients`), aggregate related identifiers in a single SQL query using `LEFT JOIN` + `COALESCE(ARRAY_AGG(...) FILTER (WHERE ... IS NOT NULL), '{}')` rather than querying per row.
5. **Pydantic Hydration at the Boundary**:
   - Map `result.mappings().one_or_none()` or `result.mappings().all()` directly into `<Entity>Response.model_validate(dict(row))` so repositories always return strongly typed Pydantic models rather than raw database rows.

## Step-by-Step Workflow
1. **Verify Schema & Models**:
   - Inspect `server/database.sql` for exact table names, column types, indexes, and junction tables.
   - Confirm `<Entity>Create`, `<Entity>Update`, and `<Entity>Response` exist in `server/app/models/<entity>.py`.
2. **Create or Update Repository Class**:
   - Place the module at `server/app/repositories/<entities>.py` (plural filename, singular class name `<Entity>Repository`).
   - Implement standard async methods: `create`, `get_by_id` (or canonical key like `get_by_roll`), `search` (with optional filter parameters + `limit`/`offset`), `update`, and `delete`.
   - Wrap multi-table inserts (e.g., inserting into `spls` and `spl_members`) within the same `AsyncSession` transaction before calling `await self.session.commit()`.
3. **Export in Package Init**:
   - Re-export the repository class in `server/app/repositories/__init__.py` and add it to `__all__`.
4. **Wire into Service Layer**:
   - Instantiate `<Entity>Repository(session)` inside `server/app/services/<entity>_service.py`—never directly inside `app/routers/` or `app/agent/tools/`.
5. **Verify Imports & Syntax**:
   - Run `cd server && python -c "import app.repositories as r; print(r.__all__)"` to verify clean compilation.

## Reference Template
See `references/repo_template.py` for the canonical async repository boilerplate and SQL aggregation pattern.