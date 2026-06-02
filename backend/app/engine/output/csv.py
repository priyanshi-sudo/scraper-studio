"""CSV output writer — streams rows to a file, header inferred from first row."""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Any


class CsvWriter:
    def __init__(self, path: str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._fh = self.path.open("w", newline="", encoding="utf-8")
        self._writer: csv.DictWriter | None = None

    async def write_many(self, rows: list[dict[str, Any]]) -> None:
        for row in rows:
            if self._writer is None:
                self._writer = csv.DictWriter(self._fh, fieldnames=list(row.keys()))
                self._writer.writeheader()
            self._writer.writerow(row)

    async def close(self) -> None:
        self._fh.close()
