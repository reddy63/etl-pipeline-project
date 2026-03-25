"""utils.py — Shared helpers: logging setup and timing decorator."""

import logging
import time
from functools import wraps
from pathlib import Path


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger that writes to console and file."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)
    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    # File
    log_dir = Path(__file__).parent.parent / "logs"
    log_dir.mkdir(exist_ok=True)
    fh = logging.FileHandler(log_dir / "etl.log")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    return logger


def timer(func):
    """Decorator: logs wall-clock time for each pipeline step."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        log = get_logger(func.__module__)
        log.info("Starting: %s", func.__name__)
        t0 = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - t0
        log.info("Finished: %s  (%.2fs)", func.__name__, elapsed)
        return result
    return wrapper
