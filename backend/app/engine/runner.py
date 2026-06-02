"""Run a recipe — Playwright session + per-host rate limiter."""
from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass
from typing import Any

from playwright.async_api import async_playwright

from app.engine.output import get_writer
from app.engine.pagination import iter_pages

log = logging.getLogger(__name__)


@dataclass
class RunStats:
    pages: int = 0
    rows: int = 0
    errors: int = 0


_host_locks: dict[str, asyncio.Semaphore] = {}


def _lock_for(host: str) -> asyncio.Semaphore:
    if host not in _host_locks:
        _host_locks[host] = asyncio.Semaphore(2)
    return _host_locks[host]


async def run_recipe(recipe: dict) -> RunStats:
    stats = RunStats()
    writer = get_writer(recipe["output"])

    async with async_playwright() as p:
        browser = await p.chromium.launch(args=[
            "--disable-blink-features=AutomationControlled",
        ])
        ctx = await browser.new_context(
            user_agent=("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                        "(KHTML, like Gecko) Chrome/126 Safari/537.36"),
            viewport={"width": 1280, "height": 800},
        )
        page = await ctx.new_page()

        host = recipe["url"].split("/")[2]
        async with _lock_for(host):
            async for url in iter_pages(page, recipe):
                try:
                    await page.goto(url, wait_until="networkidle", timeout=30_000)
                    rows = await _extract(page, recipe)
                    await writer.write_many(rows)
                    stats.pages += 1
                    stats.rows += len(rows)
                except Exception:  # noqa: BLE001
                    log.exception("page failed: %s", url)
                    stats.errors += 1

        await writer.close()
        await browser.close()
    return stats


async def _extract(page, recipe: dict) -> list[dict[str, Any]]:
    container = recipe["container"]
    fields = recipe["fields"]

    return await page.evaluate(
        """({container, fields}) => {
          return Array.from(document.querySelectorAll(container)).map(row => {
            const out = {};
            for (const f of fields) {
              const el = row.querySelector(f.selector);
              if (!el) { out[f.name] = null; continue; }
              out[f.name] = f.attr === "text" ? el.textContent.trim() : el.getAttribute(f.attr);
            }
            return out;
          });
        }""",
        {"container": container, "fields": fields},
    )
