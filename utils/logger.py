"""
utils/logger.py
Structured logger that writes to both console and logs/pipeline.log.

Format:
  2026-06-05 10:20:01 | OCEAN | SUCCESS | 25 companies found
"""

import logging
import sys
from pathlib import Path
from config import config


# ── Custom formatter ──────────────────────────────────────────────────────────

class PipelineFormatter(logging.Formatter):
    """Produces the pipe-separated format required by the spec."""

    def format(self, record: logging.LogRecord) -> str:
        stage = getattr(record, "stage", "PIPELINE")
        status = getattr(record, "status", record.levelname)
        ts = self.formatTime(record, "%Y-%m-%d %H:%M:%S")
        return f"{ts} | {stage:<10} | {status:<8} | {record.getMessage()}"


# ── Logger factory ────────────────────────────────────────────────────────────

def get_logger(name: str = "pipeline") -> logging.Logger:
    logger = logging.getLogger(name)

    if logger.handlers:          # already configured in this process
        return logger

    logger.setLevel(logging.DEBUG)
    formatter = PipelineFormatter()

    # File handler
    log_path = Path(config.LOG_FILE)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(formatter)
    logger.addHandler(fh)

    # Console handler (INFO and above only)
    sh = logging.StreamHandler(sys.stdout)
    sh.setLevel(logging.INFO)
    sh.setFormatter(formatter)
    logger.addHandler(sh)

    return logger


# ── Convenience helpers ───────────────────────────────────────────────────────

_logger = get_logger()


def log(stage: str, status: str, message: str, level: str = "info") -> None:
    """Emit a structured log line with stage and status context."""
    extra = {"stage": stage.upper(), "status": status.upper()}
    getattr(_logger, level)(message, extra=extra)
