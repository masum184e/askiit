---
name: logger-architect
description: Configures, extends, and enforces structured logging and async context correlation in server/app/core/logger.py across FastAPI routers, services, repositories, and LangGraph agent nodes. Use when adding observability, debugging async workflows, logging agent tool calls, or configuring log formatting.
---

# Structured Logger Architect

## Purpose
Provides unified, context-correlated logging across the `askiit` backend via `server/app/core/logger.py`, replacing `print()` statements and ad-hoc log formatting with ANSI-colored development output and JSON-structured production logs.

## Architectural Rules
1. **Zero `print()` Calls in Application Code**:
   - Never use `print()` inside `server/app/` (`routers/`, `services/`, `repositories/`, or `agent/`). Always obtain a module logger via `from app.core.logger import get_logger` and `logger = get_logger(__name__)`.
2. **Foundation-Layer Import Discipline**:
   - `server/app/core/logger.py` sits in the foundation layer and may only import Python standard library modules (`logging`, `json`, `sys`, `contextvars`, `datetime`) and `app.core.config.settings`. Never import `models/`, `repositories/`, `services/`, `routers/`, or `agent/` inside `logger.py`.
3. **Lazy `%s` String Formatting**:
   - Always pass arguments lazily (`logger.info("Fetched student %s", roll)`) instead of eager f-strings (`logger.info(f"Fetched student {roll}")`) so string interpolation is skipped when the active `LOG_LEVEL` filters out the message.
4. **Never Log Sensitive Data**:
   - Never log raw passwords, `password_hash`, JWT tokens, API keys (`GEMINI_API_KEY`), or full student PII payloads. Log canonical identifiers (`roll`, `spl_id`, `thread_id`) instead.
5. **Async Correlation Context (`request_id` & `thread_id`)**:
   - HTTP requests automatically bind `request_id_ctx` in `app/main.py`.
   - When entering a LangGraph run in `app/routers/chat.py` or `app/agent/nodes/guardrail.py`, bind `thread_id_ctx.set(thread_id)` inside a `try...finally` block with `thread_id_ctx.reset(token)` so all downstream tool calls and RAG steps inherit the `thread_id`.

## Step-by-Step Workflow
1. **Initialize Once at Startup**:
   - Call `setup_logging()` at the top of `server/app/main.py` before mounting routers or compiling the LangGraph `StateGraph`.
2. **Instrument Modules**:
   - Add `logger = get_logger(__name__)` at module scope in services, agent nodes, and tools.
   - Use appropriate log levels:
     - `logger.debug(...)`: Vector similarity scores, SQL filter parameters, prompt token counts.
     - `logger.info(...)`: Request completion timings, agent node transitions, tool execution summaries, FAISS index rebuild completion.
     - `logger.warning(...)`: Corrective RAG low-relevance query rewrites, empty tool result sets, rate-limit retries.
     - `logger.exception(...)`: Caught unexpected exceptions inside `except` blocks (automatically attaches stack trace).
3. **Verify Logger Output**:
   - Run `cd server && python -c "from app.core.logger import setup_logging, get_logger; setup_logging(); get_logger('test').info('Logger ready')"` to verify formatting and context filter initialization.

## Reference Snippet
See `references/agent_context_binding.py` for binding `thread_id_ctx` inside LangGraph execution nodes and tools.