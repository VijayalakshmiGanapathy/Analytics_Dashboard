"""Logging setup."""
import logging
from pathlib import Path


def configure_logging(log_dir: Path) -> logging.Logger:
    """Configure console and rotating-on-run file logging."""
    log_dir.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("comparison_analytics")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
    file_handler = logging.FileHandler(log_dir / "dashboard.log", encoding="utf-8")
    stream_handler = logging.StreamHandler()
    for handler in (file_handler, stream_handler):
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger

