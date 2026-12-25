---
name: business-service-architect
description: Designs and implements domain business logic services in server/app/services/ that orchestrate ORM repositories and enforce domain rules. Use when adding business validations, cross-entity checks, password hashing, pagination guards, or shared operations consumed by FastAPI routers and LangGraph tools.
---

# Business Service Architect

## Purpose
Centralizes all application business rules inside `server/app/services/<entity>_service.py` so that both HTTP controllers (`app/routers/`) and LangGraph agent tools (`app/agent/tools/`) share identical validation, normalization, and error-handling behavior without duplicating logic.

## Architectural Rules
1. **Single Entry Point for Data Operations**:
   - Neither `app/routers/` nor `app/agent/tools/` may instantiate `app/repositories/*` directly—all domain reads and writes must go through `app/services/*_service.py`.
   - Services may compose multiple repositories within a single `AsyncSession` (for example, `SPLService` uses both `SPLRepository` and `StudentRepository` to verify team member roll numbers before creation).
2. **Transport-Agnostic Exceptions**:
   - Services must never import `fastapi` or raise `fastapi.HTTPException`.
   - Raise domain exceptions from `app/core/exceptions.py` (`NotFoundError`, `ConflictError`, `ValidationError`, `AuthenticationError`). Global exception handlers in `app/main.py` translate these to HTTP status codes for REST clients, while `app/agent/tools/` catches `AppError` to return clean recovery messages to the Supervisor LLM.
3. **Zero Raw SQL or ORM Table Imports**:
   - Services interact with data exclusively through repository methods and Pydantic schemas (`app/models/*`). Do not write SQLAlchemy `select()` statements or import `app/db_models/*` inside `app/services/`.
4. **Defensive Input Normalization & Bounds**:
   - Normalize canonical identifiers (such as `normalize_student_roll(roll)`) and clamp pagination arguments (`safe_limit = min(max(limit, 1), 100)`) inside the service layer so callers cannot trigger unbounded queries.

## Step-by-Step Workflow
1. **Confirm Upstream & Downstream Dependencies**:
   - Verify Pydantic schemas exist in `server/app/models/<entity>.py`.
   - Verify ORM repository methods exist in `server/app/repositories/<entities>.py`.
2. **Create or Update `<Entity>Service` (`server/app/services/<entity>_service.py`)**:
   - Accept `session: AsyncSession` in `__init__` and instantiate the required repository classes (`self.repo = <Entity>Repository(session)`).
   - Implement async domain methods (`create_*`, `get_*`, `search_*`, `update_*`, `delete_*`) with explicit type annotations.
   - Deduplicate and validate foreign references (e.g., `student_rolls`) before invoking repository `create()` methods.
3. **Export in Package Init**:
   - Re-export `<Entity>Service` in `server/app/services/__init__.py` and add it to `__all__`.
4. **Wire into Consumers**:
   - Inject `<Entity>Service(db)` in `server/app/routers/<entities>.py` via FastAPI `Depends`.
   - Instantiate `<Entity>Service(session)` inside `async with AsyncSessionLocal() as session:` blocks in `server/app/agent/tools/<entity>_tools.py`.
5. **Verify Compilation**:
   - Run `cd server && python -c "import app.services as s; print(s.__all__)"` to confirm clean imports and zero circular dependencies.

## Reference Pattern
See `references/service_pattern.py` for the canonical service template and exception-handling conventions.