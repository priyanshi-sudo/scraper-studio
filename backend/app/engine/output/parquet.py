"""Parquet output writer — buffers rows, writes one file on close via pyarrow."""
from __future__ import annotations

from pathlib import Path
from typing import Any


class ParquetWriter:
    def __init__(self, path: str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._rows: list[dict[str, Any]] = []

    async def write_many(self, rows: list[dict[str, Any]]) -> None:
        self._rows.extend(rows)

    async def close(self) -> None:
        import pyarrow as pa
        import pyarrow.parquet as pq

        table = pa.Table.from_pylist(self._rows)
        pq.write_table(table, self.path)
