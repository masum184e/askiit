---
name: agent-tool-builder
description: Creates, validates, and registers typed async LangGraph @tool wrappers in server/app/agent/tools/ backed by app/services/*_service.py, external APIs, or Corrective RAG. Use when adding new model tools, exposing domain queries to the Supervisor agent, or updating tool schemas in registry.py.
---

# Agent Tool Builder

## Purpose
Standardizes all callable model tools in `server/app/agent/tools/` so the LangGraph Supervisor (`supervisor.py`) and `ToolNode` (`graph.py`) execute strongly typed, async, token-safe operations without exposing raw SQL or crashing the agent loop.

## Architectural Rules
1. **Service-Layer Delegation Only**:
   - Domain tools must open a short-lived `AsyncSessionLocal()` context manager and call `app/services/*_service.py` (`StudentService`, `SPLService`, `AchievementService`).
   - Never import `app/repositories/*`, `app/db_models/*`, or write SQL inside `app/agent/tools/`.
2. **Async-First Execution**:
   - Always define I/O-bound tools (DB lookups, `httpx` API requests, vector search) as `async def` so LangGraph's `ToolNode` can run parallel tool calls concurrently on the same event loop.
   - Never call `asyncio.run()` inside a tool.
3. **Explicit Pydantic `args_schema` & Docstrings**:
   - Every `@tool` must declare `args_schema=<InputModel>` with clear `Field(..., description=...)` annotations and numeric bounds (`ge`, `le`).
   - Write a crisp one-line docstring describing *when* the Supervisor should select the tool and *what* it returns.
4. **Never Raise Unhandled Exceptions**:
   - Catch `AppError` (domain errors) and unexpected `Exception` inside every tool, log with `logger.warning` / `logger.exception`, and return a plain-text recovery message so the Supervisor can explain the issue or re-plan.
5. **Token-Safe Output Capping**:
   - Serialize all database and API list outputs through `format_tool_output(...)` (`app/agent/utils/truncation.py`), respecting `settings.TOOL_OUTPUT_MAX_ITEMS` and `settings.TOOL_OUTPUT_MAX_CHARS`.

## Step-by-Step Workflow
1. **Confirm Upstream Service Method**:
   - Verify the required business operation exists in `server/app/services/<entity>_service.py`. Add it there first if missing.
2. **Define Input Schema & `@tool` Function**:
   - Add `<Action>Input(BaseModel)` and `async def <tool_name>(...) -> str` in `server/app/agent/tools/<domain>_tools.py`.
3. **Register in `registry.py`**:
   - Import the new tool into `server/app/agent/tools/registry.py` and append it to `ALL_AGENT_TOOLS`.
4. **Add Evaluation Case**:
   - Add at least one routing test case (expected tool name and arguments) to `server/evals/datasets/tool_routing.jsonl`.
5. **Verify Tool Binding**:
   - Run `cd server && python -c "from app.agent.tools import ALL_AGENT_TOOLS; print([t.name for t in ALL_AGENT_TOOLS])"` to confirm every schema compiles cleanly.

## Reference Template
See `references/tool_template.py` for the canonical async LangGraph tool boilerplate.