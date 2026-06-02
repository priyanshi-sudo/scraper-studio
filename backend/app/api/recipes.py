"""Recipe CRUD + selector inference."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.engine.selector_infer import build_selector

router = APIRouter()

_RECIPES: dict[str, dict] = {}


class Field(BaseModel):
    name: str
    selector: str
    attr: str = "text"
    transform: str | None = None


class Recipe(BaseModel):
    name: str
    url: str
    container: str
    fields: list[Field]
    pagination: dict | None = None
    output: dict = {"type": "json", "path": "out/result.json"}


class InferRequest(BaseModel):
    # Nodes from <body> down to the clicked element, as captured in the browser.
    target_path: list[dict]


@router.post("")
async def create_recipe(recipe: Recipe) -> dict:
    rid = str(uuid.uuid4())
    _RECIPES[rid] = recipe.model_dump()
    return {"id": rid, **_RECIPES[rid]}


@router.get("")
async def list_recipes() -> list[dict]:
    return [{"id": k, "name": v["name"], "url": v["url"]} for k, v in _RECIPES.items()]


@router.get("/{rid}")
async def get_recipe(rid: str) -> dict:
    if rid not in _RECIPES:
        raise HTTPException(404, "recipe not found")
    return {"id": rid, **_RECIPES[rid]}


@router.delete("/{rid}", status_code=204)
async def delete_recipe(rid: str) -> None:
    _RECIPES.pop(rid, None)


@router.post("/infer")
async def infer(req: InferRequest) -> dict:
    """Turn a clicked element path into a generalised CSS selector."""
    sel = build_selector(req.target_path)
    return {"css": sel.css, "container": sel.parent, "sample_count": sel.sample_count}


def get_recipe_dict(rid: str) -> dict | None:
    return _RECIPES.get(rid)
