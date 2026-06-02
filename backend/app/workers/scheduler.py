"""APScheduler wrapper for recurring recipe runs."""
from __future__ import annotations

from collections.abc import Awaitable, Callable

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = AsyncIOScheduler()


def start() -> None:
    if not scheduler.running:
        scheduler.start()


def shutdown() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)


def add_cron_job(job_id: str, cron: str, func: Callable[..., Awaitable], **kwargs) -> None:
    """Schedule `func(**kwargs)` on a standard 5-field cron expression."""
    scheduler.add_job(
        func,
        trigger=CronTrigger.from_crontab(cron),
        id=job_id,
        kwargs=kwargs,
        replace_existing=True,
    )


def remove_job(job_id: str) -> None:
    if scheduler.get_job(job_id):
        scheduler.remove_job(job_id)


def list_jobs() -> list[dict]:
    return [
        {"id": j.id, "next_run": str(j.next_run_time)} for j in scheduler.get_jobs()
    ]
