import time
import asyncio
from sqlalchemy import text
from fastapi import FastAPI, Request
from contextlib import asynccontextmanager
from sqlalchemy.exc import SQLAlchemyError
from fastapi.middleware.cors import CORSMiddleware

from app.db.session import engine
from app.core.config import settings
from app.routers import student, chat
from app.core.logging import get_logger
from app.utils.helper import error_response
from app.agent.tracing import setup_tracing
from app.utils.log_color import (
    color_for_status,
    FAILED_COLOR,
    RESET,
    REQUEST_COLOR,
)

log = get_logger(__name__)


# # Lifespan
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     # log.info("Starting AskIIT API...")

#     # Database connectivity check
#     try:
#         # log.info("Checking database connection...")

#         async with engine.connect() as conn:
#             await conn.execute(text("SELECT 1"))

#         # log.info("Database connection successful")

#         # RAG index
#         # try:
#             # loaded = await asyncio.to_thread(rag_service.load_vector_store)
#             # log.info("RAG index loaded" if loaded else "RAG index not found; upload PDFs to create it")
#         # except Exception:
#             # log.exception("RAG index load failed")

#     except Exception:
#         # log.exception("Database connection failed")

#     # Shutdown
#     # yield

#     # log.info("AskIIT API shutting down")

#     # Dispose database connections
#     try:
#         await engine.dispose()
#         # log.info("Database connections closed")
#     except Exception:
#         # log.exception("Database shutdown failed")


# Application startup
log.info("Booting AskIIT API...")

# Tracing setup
# try:
#     with StepTimer(log, "Tracing setup"):
setup_tracing()
# except Exception:
#     log.exception("Tracing initialization failed")


app = FastAPI(
    title="AskIIT API",
    description="AskIIT Backend API",
    version="1.0.0",
    # lifespan=lifespan,
)


# Exception handlers
@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_handler(request: Request, exc: SQLAlchemyError):
    log.exception(
        "DB error | %s %s",
        request.method,
        request.url.path,
    )

    return error_response(
        error_type="DatabaseError",
        message="Database error.",
        hint="Check the database connection or query.",
        status_code=500,
    )

@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception):
    log.exception(
        "Unhandled error | %s %s",
        request.method,
        request.url.path,
    )

    return error_response(
        error_type="ServerError",
        message="Internal server error.",
        hint="Unexpected server error.",
        status_code=500,
    )

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()

    log.info(
        "%s--> %s %s%s",
        REQUEST_COLOR,
        request.method,
        request.url.path,
        RESET,
    )

    try:
        response = await call_next(request)

    except Exception:
        elapsed = time.perf_counter() - start

        log.error(
            "%s<-- %s %s FAILED after %.3fs%s",
            FAILED_COLOR,
            request.method,
            request.url.path,
            elapsed,
            RESET,
        )

        raise

    elapsed = time.perf_counter() - start
    color = color_for_status(response.status_code)

    log.info(
        "%s<-- %s %s %d (%.3fs)%s",
        color,
        request.method,
        request.url.path,
        response.status_code,
        elapsed,
        RESET,
    )

    return response


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Routers
_ROUTERS = [
    (chat.router, "Chat"),
    # (achievements.router, "Achievements"),
    (student.router, "Students"),
    # (spls.router, "SPLs"),
]

for router, tag in _ROUTERS:
    app.include_router(router, prefix="/api", tags=[tag])
    log.info("Registered router '%s' under /api", tag)

# Health check
@app.get("/health", tags=["Health"])
async def health():
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
        }

    except SQLAlchemyError:
        log.exception("Database health check failed")

        return error_response(
            error_type="DatabaseError",
            message="Database connection failed.",
            hint="Check the database connection.",
            status_code=503,
        )


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "AskIIT FastAPI backend is running",
        "status": "healthy",
    }


# Local development entry point
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_config=None,
    )
