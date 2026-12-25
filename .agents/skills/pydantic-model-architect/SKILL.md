---
name: pydantic-model-architect
description: Designs, creates, and updates Pydantic v2 request/response schemas and domain models in server/app/models/. Use when adding new database entities, modifying API payloads, defining LangGraph tool input/output schemas, or syncing models with database.sql and client/src/lib/types.ts.
---

# Pydantic Model Architect

## Purpose
Standardizes all data contracts in `server/app/models/` using Pydantic v2 so that FastAPI routers (`app/routers/`), repositories (`app/repositories/`), services (`app/services/`), and LangGraph agent tools (`app/agent/tools/`) share validated, type-safe schemas without duplication.

## Architectural Rules
1. **Inherit from `DomainBaseModel`**:
   - Every domain schema (`Student*`, `SPL*`, `Achievement*`, or new entities) must inherit from `DomainBaseModel` (defined in `app/models/student.py` or a shared base) so `from_attributes=True`, `populate_by_name=True`, and `str_strip_whitespace=True` remain uniform across the backend.
2. **Strict Schema Separation (CRUD Lifecycle)**:
   - For every persistent entity `<Entity>`, define four classes:
     - `<Entity>Base`: Shared fields and `@field_validator` normalizers.
     - `<Entity>Create(<Entity>Base)`: Fields required on creation; must set `model_config = ConfigDict(extra="forbid")` to reject unknown payload keys.
     - `<Entity>Update(DomainBaseModel)`: All fields optional (`T | None = None`) with `extra="forbid"` for partial `PATCH`/`PUT` updates.
     - `<Entity>Response(<Entity>Base)`: Adds DB-generated fields (`id`, `created_at`, `updated_at`) for API serialization.
3. **Zero Database or Agent Imports**:
   - Files in `server/app/models/` must only import Python standard library modules, `pydantic`, and sibling model modules. Never import `app.database`, `app.repositories`, `app.services`, or `langchain_core` inside `app/models/`.
4. **No Password or Secret Leaks**:
   - Sensitive fields like `password` or `password_hash` belong exclusively on `<Entity>Create` or internal repository models—never on `<Entity>Base` or `<Entity>Response`.

## Step-by-Step Workflow
1. **Inspect Database Schema**:
   - Read `server/database.sql` to verify column names, nullability, `CHECK` constraints, and foreign-key relationships (e.g., `student_rolls` junction tables).
2. **Create or Update Model File**:
   - Place the module at `server/app/models/<entity>.py`.
   - Use Python 3.11+ union syntax (`str | None = None`) rather than `Optional[str]`.
   - Add `Field(...)` constraints (`min_length`, `max_length`, `ge`, `le`, `examples`, `description`)—these descriptions automatically populate both OpenAPI docs and LLM tool schemas.
   - Normalize canonical identifiers (such as IIT student roll numbers via `@field_validator("roll", mode="before")`) inside the model layer so downstream repositories always receive normalized strings.
3. **Export Public Symbols**:
   - Re-export all new classes in `server/app/models/__init__.py` and add them to `__all__`.
4. **Synchronize Downstream Consumers**:
   - Update corresponding SQL queries in `server/app/repositories/<entity>.py`.
   - Update TypeScript interfaces in `client/src/lib/types.ts` if the model is exposed via REST or SSE endpoints.
5. **Validate Compilation**:
   - Run `cd server && python -c "import app.models as m; print(m.__all__)"` to verify zero circular imports or Pydantic schema errors.

## Reference Checklist
See `references/schema_checklist.md` for field-type mappings between PostgreSQL (`database.sql`), Pydantic v2 (`server/app/models/`), and TypeScript (`client/src/lib/types.ts`).