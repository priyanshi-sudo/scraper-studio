import asyncio
import json
from pathlib import Path

from app.engine.output import get_writer
from app.engine.output.csv import CsvWriter
from app.engine.pagination import iter_pages
from app.engine.selector_infer import build_selector, looks_hashed


def test_build_selector_generalises_listing():
    target_path = [
        {"tag": "body", "classList": [], "children": []},
        {
            "tag": "div",
            "classList": ["list"],
            "children": [
                {"tag": "div", "classList": ["row"]},
                {"tag": "div", "classList": ["row"]},
                {"tag": "div", "classList": ["row"]},
            ],
        },
        {"tag": "div", "classList": ["row"], "children": [{"tag": "a", "classList": ["title"]}]},
        {"tag": "a", "classList": ["title"]},
    ]
    sel = build_selector(target_path)
    assert sel.css == "div.list > div.row > a.title"
    assert sel.parent == "div.list > div.row"
    assert sel.sample_count == 3


def test_looks_hashed():
    assert looks_hashed("css-1a2b3c")
    assert looks_hashed("_a1b2c3d4")
    assert not looks_hashed("product-title")


class _FakePage:
    def __init__(self, hrefs):
        self._hrefs = list(hrefs)

    async def evaluate(self, _js, _sel):
        return self._hrefs.pop(0) if self._hrefs else None


def test_iter_pages_follows_next_link():
    async def collect():
        page = _FakePage(["https://x.com/p2", "https://x.com/p3"])
        recipe = {
            "url": "https://x.com/p1",
            "pagination": {"type": "next_link", "selector": "a.next", "max_pages": 3},
        }
        return [url async for url in iter_pages(page, recipe)]

    urls = asyncio.run(collect())
    assert urls == ["https://x.com/p1", "https://x.com/p2", "https://x.com/p3"]


def test_csv_writer_roundtrip(tmp_path):
    async def go():
        path = tmp_path / "out.csv"
        writer = CsvWriter(str(path))
        await writer.write_many([{"a": "1", "b": "x"}, {"a": "2", "b": "y"}])
        await writer.close()
        return path.read_text()

    text = asyncio.run(go())
    assert "a,b" in text
    assert "1,x" in text


def test_get_writer_json(tmp_path):
    async def go():
        path = tmp_path / "out.json"
        writer = get_writer({"type": "json", "path": str(path)})
        await writer.write_many([{"k": "v"}])
        await writer.close()
        return json.loads(Path(path).read_text())

    assert asyncio.run(go()) == [{"k": "v"}]
