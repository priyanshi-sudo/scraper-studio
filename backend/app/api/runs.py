"""Run endpoints — trigger a recipe and view run history."""
from __future__ import annotations

import uuid
from dataclasses import asdict
from datetime import datetime

from fastapi import APIRouter, HTTPException

from app.api.recipes import get_recipe_dict
from app.engine.runner import run_recipe

router = APIRouter()

# In-memory run log; swap for a table in production.
_RUNS: list[dict] = []


@router.post("/{recipe_id}")
async def trigger_run(recipe_id: str) -> dict:
    recipe = get_recipe_dict(recipe_id)
    if recipe is None:
        raise HTTPException(404, "recipe not found")

    run_id = str(uuid.uuid4())
    started = datetime.utcnow()
    try:
        stats = await run_recipe(recipe)
        record = {
            "id": run_id,
            "recipe_id": recipe_id,
            "status": "ok",
            "started_at": started.isoformat(),
            **asdict(stats),
        }
    except Exception as exc:  # noqa: BLE001
        record = {
            "id": run_id,
            "recipe_id": recipe_id,
            "status": "error",
            "started_at": started.isoformat(),
            "error": str(exc),
        }
    _RUNS.insert(0, record)
    return record


@router.get("")
async def list_runs() -> list[dict]:
    return _RUNS[:100]
