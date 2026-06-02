"""Postgres output writer — upserts scraped rows into a JSONB-backed table."""
from __future__ import annotations

import json
from typing import Any


class PostgresWriter:
    def __init__(self, dsn: str, table: str):
        self.dsn = dsn
        self.table = table
        self._conn = None

    async def _connect(self):
        if self._conn is None:
            import asyncpg

            self._conn = await asyncpg.connect(self.dsn)
            await self._conn.execute(
                f"CREATE TABLE IF NOT EXISTS {self.table} "
                "(id BIGSERIAL PRIMARY KEY, data JSONB, scraped_at TIMESTAMPTZ DEFAULT now())"
            )
        return self._conn

    async def write_many(self, rows: list[dict[str, Any]]) -> None:
        if not rows:
            return
        conn = await self._connect()
        await conn.executemany(
            f"INSERT INTO {self.table} (data) VALUES ($1)",
            [(json.dumps(r),) for r in rows],
        )

    async def close(self) -> None:
        if self._conn is not None:
            await self._conn.close()
