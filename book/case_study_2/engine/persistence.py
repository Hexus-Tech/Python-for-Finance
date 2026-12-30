from __future__ import annotations

import json
import os
import tempfile
from hashlib import sha256
from pathlib import Path
from typing import Any

import pandas as pd


def prepare_output_dirs(base_dir: Path) -> dict[str, Path]:
    paths = {
        "data": base_dir / "data",
        "reports": base_dir / "reports",
    }
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    return paths


def atomic_write_text(text: str, path: Path) -> Path:
    """Write a complete UTF-8 artifact and replace the previous copy atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
        text=True,
    )
    temporary_path = Path(temporary_name)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_path, path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()
    return path


def write_frame(frame: pd.DataFrame, path: Path) -> Path:
    return atomic_write_text(frame.to_csv(index=False), path)


def write_json(payload: dict[str, Any], path: Path) -> Path:
    return atomic_write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", path)


def content_hash(payload: Any) -> str:
    """Return a stable digest for an input or configuration payload."""
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return sha256(serialized.encode("utf-8")).hexdigest()
