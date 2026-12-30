from __future__ import annotations

import json
import logging
from pathlib import Path

from engine.persistence import atomic_write_text


def configure_logger(path: Path) -> logging.Logger:
    path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("case_study_2")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    close_logger(logger)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler = logging.FileHandler(path, mode="w", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    return logger


def close_logger(logger: logging.Logger) -> None:
    """Flush, detach, and close every handler owned by the local engine logger."""
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        try:
            handler.flush()
        finally:
            handler.close()


class StructuredEventLog:
    """Small deterministic JSONL event stream for local observability."""

    def __init__(self, path: Path, run_id: str) -> None:
        self.path = path
        self.run_id = run_id
        self.events: list[dict] = []

    def emit(self, event: str, phase: str, level: str = "INFO", **details: object) -> None:
        record = {
            "sequence": len(self.events) + 1,
            "run_id": self.run_id,
            "level": level,
            "phase": phase,
            "event": event,
            "details": details,
        }
        self.events.append(record)
        payload = "\n".join(json.dumps(item, sort_keys=True) for item in self.events) + "\n"
        atomic_write_text(payload, self.path)
