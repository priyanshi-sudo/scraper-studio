"""Scraper Studio — FastAPI entrypoint."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import recipes, runs, schedule
from app.workers import scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    try:
        yield
    finally:
        scheduler.shutdown()


app = FastAPI(title="Scraper Studio", version="0.2.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recipes.router, prefix="/api/recipes", tags=["recipes"])
app.include_router(runs.router, prefix="/api/runs", tags=["runs"])
app.include_router(schedule.router, prefix="/api/schedule", tags=["schedule"])


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "version": app.version}
