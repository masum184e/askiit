---
name: fastapi-router-architect
description: Creates and maintains thin FastAPI HTTP controllers and SSE streaming endpoints in server/app/routers/. Use when exposing new REST endpoints, wiring service dependencies via Annotated Depends, adding query/path validation, or updating LangGraph SSE streaming routes.
---

# FastAPI Router Architect

## Purpose
Keeps HTTP transport, OpenAPI documentation, status codes, and Server-Sent Events (SSE) streaming isolated inside `server/app/routers/` while delegating 100% of business logic and data access to `server/app/services/` and `server/app/agent/`.

## Architectural Rules
1. **Thin Controllers Only**:
   - Route handlers in `app/routers/*.py` must contain zero business logic, zero SQL queries, and zero direct repository imports.
   - Every REST endpoint delegates immediately to an injected service (`StudentServiceDep`, `SPLServiceDep`, `AchievementServiceDep` from `app/routers/dependencies.py`).
2. **Use `Annotated` Dependency Aliases**:
   - Define reusable `Annotated[<Service>, Depends(get_<service>)]` aliases in `app/routers/dependencies.py` rather than repeating `Depends(...)` across individual route signatures.
3. **Centralized Exception Translation**:
   - Do not wrap standard CRUD route bodies in `try...except` blocks. Services raise `AppError` subclasses (`NotFoundError`, `ConflictError`, `ValidationError`, `AuthenticationError`), which the global `@app.exception_handler(AppError)` in `app/main.py` converts into HTTP responses automatically.
4. **Explicit Response Models & Status Codes**:
   - Always declare `response_model=...` on decorators (`@router.get`, `@router.post`, `@router.patch`) so FastAPI validates and filters outbound payloads.
   - Use `status.HTTP_201_CREATED` for resource creation and `status.HTTP_204_NO_CONTENT` (returning `None`) for deletions.
5. **SSE Streaming Conventions (`app/routers/chat.py`)**:
   - Format events strictly as `event: <type>\ndata: <json>\n\n` using `media_type="text/event-stream"` with `"Cache-Control": "no-cache"` and `"X-Accel-Buffering": "no"` headers so reverse proxies (Nginx/Cloudflare) do not buffer tokens.
   - Always check `await request.is_disconnected()` inside async stream generators to abort LangGraph execution cleanly when a client closes the tab.

## Step-by-Step Workflow
1. **Verify Service & Schemas**:
   - Confirm request/response schemas exist in `server/app/models/<entity>.py`.
   - Confirm service methods exist in `server/app/services/<entity>_service.py`.
2. **Register Dependency Alias (if new domain)**:
   - Add `get_<entity>_service` and `<Entity>ServiceDep` in `server/app/routers/dependencies.py`.
3. **Create or Update Router (`server/app/routers/<entities>.py`)**:
   - Instantiate `router = APIRouter()`.
   - Implement REST endpoints (`POST /`, `GET /`, `GET /{id}`, `PATCH /{id}`, `DELETE /{id}`) with `Query(...)` bounds on pagination/search filters.
4. **Mount Router in Application Entrypoint**:
   - Export the module in `server/app/routers/__init__.py` and register it in `server/app/main.py` via `app.include_router(..., prefix="/api/<entities>", tags=[...])`.
5. **Verify OpenAPI Schema**:
   - Run `cd server && python -c "from app.main import app; print([r.path for r in app.routes])"` to verify all routes and Pydantic schemas compile without errors.