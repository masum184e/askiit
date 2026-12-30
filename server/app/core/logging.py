
import logging
import sys


LOG_LEVEL = logging.INFO


def _configure_logging() -> None:
    """Configure basic application logging."""

    root = logging.getLogger()
    root.setLevel(LOG_LEVEL)

    # --- Console: color if TTY, plain if piped ---
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(LOG_LEVEL)

    formatter = logging.Formatter(
        "%(levelname)s | %(name)s | %(message)s"
    )

    console_handler.setFormatter(formatter)

    root.addHandler(console_handler)


_configured = False


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger."""

    global _configured

    if not _configured:
        _configure_logging()
        _configured = True

    return logging.getLogger(name)
