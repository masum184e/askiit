---
name: config-settings-architect
description: Manages environment variables, typed application settings, and secrets in server/app/core/config.py and server/.env.example using pydantic-settings. Use when adding new API keys, configuring LLM model tiers, adjusting agent loop guardrails, or resolving environment loading issues.
---

# Config & Settings Architect

## Purpose
Centralizes all environment-driven configuration in `server/app/core/config.py` using `pydantic-settings` (`BaseSettings` + `SettingsConfigDict`) so that every module in `server/app/` reads validated, strongly typed settings rather than calling `os.getenv()` directly.

## Architectural Rules
1. **Zero Direct `os.getenv()` Calls**:
   - Never call `os.getenv()` or `os.environ[...]` inside `routers/`, `services/`, `repositories/`, or `agent/`. Always import `from app.core.config import settings` (or `get_settings` for FastAPI `Depends` overrides in tests).
2. **Foundation-Layer Isolation**:
   - `server/app/core/config.py` sits at the bottom of the dependency hierarchy and may only import Python standard library modules (`functools`, `pathlib`, `typing`), `pydantic`, and `pydantic_settings`. Never import internal `app.*` modules inside `config.py`.
3. **Wrap Credentials in `SecretStr`**:
   - All secrets (`GEMINI_API_KEY`, `JWT_SECRET_KEY`, third-party tokens) must be typed as `pydantic.SecretStr` so they are masked (`**********`) in stack traces, `repr()`, and debug logs. Access the raw value explicitly via `settings.GEMINI_API_KEY.get_secret_value()` only at the client initialization boundary.
4. **Path Anchoring via `SERVER_ROOT`**:
   - Resolve filesystem paths (`FAISS_INDEX_DIR`, `SYLLABUS_PDF_DIR`, `SKILLS_DIR`, `.env`) relative to `SERVER_ROOT = Path(__file__).resolve().parents[2]` rather than relative working-directory strings (`"./static/..."`) so commands succeed regardless of whether `uvicorn` or `pytest` is invoked from `askiit/` or `askiit/server/`.
5. **Keep `.env.example` Synchronized**:
   - Every new required or optional field added to `Settings` must be documented with a safe placeholder value in `server/.env.example`. Never commit a real `.env` file.

## Step-by-Step Workflow
1. **Add Field to `Settings` (`server/app/core/config.py`)**:
   - Choose an explicit type annotation (`str`, `int`, `float`, `bool`, `Literal[...]`, `Path`, or `SecretStr`).
   - Add `Field(...)` bounds (`ge`, `le`, `min_length`) for numeric guardrails and secrets so misconfigured deployments fail fast on startup.
2. **Update `server/.env.example`**:
   - Add the corresponding `KEY=placeholder` entry under the matching section comment.
3. **Consume in Target Module**:
   - Import `settings` from `app.core.config` in `database.py`, `core/logger.py`, `agent/models.py`, or `agent/nodes/evaluator.py`.
   - For unit tests, override `get_settings` via `app.dependency_overrides[get_settings]` or clear the cache with `get_settings.cache_clear()`.
4. **Verify Startup Validation**:
   - Run `cd server && python -c "from app.core.config import settings; print(settings.APP_NAME, settings.ENVIRONMENT)"` to confirm `.env` parsing and type validation pass cleanly.