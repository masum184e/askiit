
import sys
import time
import logging

from app.core.config import settings

LOG_DIR = settings.LOG_DIR

LOG_LEVEL = getattr(logging, settings.LOG_LEVEL)

DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Plain format — goes into the log file (and into the console when not a TTY - Teletypewriter: text-based terminal interface).
FILE_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s"

# Console format — padding is done by ColorFormatter so ANSI codes don't count toward the width specifiers.
CONSOLE_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"

def _configure_logging() -> None:
    """Configure basic application logging."""

    root = logging.getLogger()
    root.setLevel(LOG_LEVEL)

    # Remove previously configured root handlers.
    root.handlers.clear()

    # Suppress noisy third-party loggers.
    for name in settings.NOISY_LOGGERS:
        logger = logging.getLogger(name)
    
        logger.setLevel(logging.WARNING)
        logger.handlers.clear()
        logger.propagate = True

    # Route Uvicorn logs through root handlers.
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        logger = logging.getLogger(name)
        logger.handlers.clear()
        logger.propagate = True

    # --- Console logging ---
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(LOG_LEVEL)

    formatter = logging.Formatter(
        fmt=CONSOLE_FORMAT,
        datefmt=DATE_FORMAT,
    )

    console_handler.setFormatter(formatter)
    root.addHandler(console_handler)

    # --- File logging ---
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    run_stamp = time.strftime("%Y%m%d_%H%M%S")
    log_file = LOG_DIR / f"run_{run_stamp}.log"

    file_handler = logging.FileHandler(
        log_file,
        encoding="utf-8",
    )

    file_handler.setLevel(LOG_LEVEL)

    file_handler.setFormatter(
        logging.Formatter(
            fmt=FILE_FORMAT,
            datefmt=DATE_FORMAT,
        )
    )

    root.addHandler(file_handler)

    root.info("Logging initialized -> %s", log_file)


_configured = False


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger."""

    global _configured

    if not _configured:
        _configure_logging()
        _configured = True

    return logging.getLogger(name)
