"""Pagination strategies — yield the sequence of URLs a run should visit.

The runner navigates to each yielded URL, so for `next_link` pagination we read
the "next" anchor off the page the runner *just* loaded to discover the URL
after it.
"""
from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

_NEXT_HREF_JS = """
(selector) => {
  const a = document.querySelector(selector);
  return a ? a.href : null;
}
"""


async def iter_pages(page: Any, recipe: dict) -> AsyncIterator[str]:
    start = recipe["url"]
    yield start

    pagination = recipe.get("pagination") or {}
    if pagination.get("type") != "next_link":
        return

    selector = pagination["selector"]
    max_pages = int(pagination.get("max_pages", 1))

    # The runner has now loaded `start`; read its "next" link, and so on.
    for _ in range(max_pages - 1):
        href = await page.evaluate(_NEXT_HREF_JS, selector)
        if not href:
            return
        yield href
