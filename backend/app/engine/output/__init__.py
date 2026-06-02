"""Output writer factory.

Each writer exposes ``async write_many(rows)`` and ``async close()`` so the
runner can stream rows out incrementally and flush at the end.
"""
from __future__ import annotations

from typing import Any, Protocol


class Writer(Protocol):
    async def write_many(self, rows: list[dict[str, Any]]) -> None: ...
    async def close(self) -> None: ...


def get_writer(output: dict) -> Writer:
    kind = output.get("type", "json")
    if kind == "csv":
        from app.engine.output.csv import CsvWriter

        return CsvWriter(output["path"])
    if kind == "json":
        from app.engine.output.json_writer import JsonWriter

        return JsonWriter(output["path"])
    if kind == "parquet":
        from app.engine.output.parquet import ParquetWriter

        return ParquetWriter(output["path"])
    if kind == "postgres":
        from app.engine.output.postgres import PostgresWriter

        return PostgresWriter(output["dsn"], output["table"])
    raise ValueError(f"unknown output type: {kind!r}")
