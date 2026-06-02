"""Schedule endpoints — run a recipe on a cron expression."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.api.recipes import get_recipe_dict
from app.engine.runner import run_recipe
from app.workers import scheduler

router = APIRouter()


class ScheduleBody(BaseModel):
    recipe_id: str
    cron: str  # 5-field crontab, e.g. "0 9 * * *"


async def _run_job(recipe_id: str) -> None:
    recipe = get_recipe_dict(recipe_id)
    if recipe:
        await run_recipe(recipe)


@router.post("")
async def create_schedule(body: ScheduleBody) -> dict:
    if get_recipe_dict(body.recipe_id) is None:
        raise HTTPException(404, "recipe not found")
    job_id = f"recipe:{body.recipe_id}"
    scheduler.add_cron_job(job_id, body.cron, _run_job, recipe_id=body.recipe_id)
    return {"job_id": job_id, "cron": body.cron}


@router.get("")
async def list_schedules() -> list[dict]:
    return scheduler.list_jobs()


@router.delete("/{recipe_id}", status_code=204)
async def delete_schedule(recipe_id: str) -> None:
    scheduler.remove_job(f"recipe:{recipe_id}")
