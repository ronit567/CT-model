"""Centralized logging utilities."""

from __future__ import annotations

import logging
import sys
from typing import Optional


def configure_logging(level: int | str = logging.INFO, *, timestamp: bool = True) -> None:
    """Configure root logger with consistent formatting.

    Parameters
    ----------
    level:
        Logging level for the root logger.
    timestamp:
        Include timestamp in log entries when True.
    """

    if isinstance(level, str):
        resolved = logging.getLevelName(level.upper())
        level = resolved if isinstance(resolved, int) else logging.INFO
    handlers: list[logging.Handler] = []
    stream_handler = logging.StreamHandler(sys.stdout)
    fmt_template = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    if not timestamp:
        fmt_template = "%(levelname)-8s | %(name)s | %(message)s"
    stream_handler.setFormatter(logging.Formatter(fmt_template))
    handlers.append(stream_handler)

    logging.basicConfig(level=level, handlers=handlers, force=True)


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """Return a module logger."""

    return logging.getLogger(name if name else __name__)
