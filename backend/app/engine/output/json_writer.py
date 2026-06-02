"""JSON output writer — collects rows and writes a single JSON array on close."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class JsonWriter:
    def __init__(self, path: str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._rows: list[dict[str, Any]] = []

    async def write_many(self, rows: list[dict[str, Any]]) -> None:
        self._rows.extend(rows)

    async def close(self) -> None:
        self.path.write_text(json.dumps(self._rows, indent=2, default=str))
