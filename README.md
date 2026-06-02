# Scraper Studio

> No-code web scraping platform. Point at a URL, click the data you want, save the recipe, run or schedule it. **Playwright + FastAPI + Next.js**.

![Stack](https://img.shields.io/badge/Playwright-headless-2EAD33) ![Stack](https://img.shields.io/badge/FastAPI-async-009688) ![Stack](https://img.shields.io/badge/Next.js-15-black) ![License](https://img.shields.io/badge/license-MIT-green)

## What it does

Scraper Studio turns a manually-clicked selection into a portable recipe:

1. Open a URL in the studio.
2. Click an item; the **selector inference engine** generalises it into a stable CSS rule (avoiding hashed CSS-in-JS classes).
3. Confirm the per-row fields.
4. Save the recipe as JSON and run it on demand or on a cron schedule.

Each run is a Playwright job with stealth flags, a per-host rate limiter, pagination, and a pluggable output writer (CSV / JSON / Parquet / Postgres).

## Why it isn't just `requests + bs4`

- Modern sites render with JS — Playwright handles that
- **Selector inference** picks semantic classes that survive re-renders
- Stealth flags + randomised viewport reduce trivial bot blocks
- Per-host concurrency limiter (semaphore)
- Recoverable failures — per-page error isolation; runs report `pages / rows / errors`

## Recipe schema

```json
{
  "name": "Hacker News front page",
  "url": "https://news.ycombinator.com",
  "container": "tr.athing",
  "fields": [
    { "name": "title", "selector": "td.title > span > a", "attr": "text" },
    { "name": "url", "selector": "td.title > span > a", "attr": "href" }
  ],
  "pagination": { "type": "next_link", "selector": "a.morelink", "max_pages": 3 },
  "output": { "type": "csv", "path": "out/hn.csv" }
}
```

## Architecture

```
Next.js builder ──► /api/recipes ──► recipe store
                ──► /api/recipes/infer ──► selector_infer (click path → CSS)
                ──► /api/runs/{id} ──► run_recipe (Playwright)
                                          ├─ iter_pages (pagination)
                                          ├─ per-host rate limiter
                                          └─ get_writer (csv/json/parquet/postgres)
                ──► /api/schedule ──► APScheduler (cron)
```

## Tech stack

| Layer | Choice |
|---|---|
| Frontend | Next.js 15, Tailwind CSS |
| Backend | FastAPI, Playwright (async), APScheduler |
| Output | CSV / JSON (stdlib), Parquet (`pyarrow`), Postgres (`asyncpg`) |

## Quick start

```bash
docker compose up --build           # API :8000, web :3000

# local dev
cd backend
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium         # one-time browser download
uvicorn app.main:app --reload

cd ../frontend && npm install && npm run dev
```

## Configuration

Backend env (`backend/.env`):

| Variable | Purpose |
|---|---|
| `CORS_ORIGINS` | Allowed origins |
| `SCRAPER_DATABASE_URL` | Default DSN for the `postgres` output writer |

Frontend: `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`).

## API reference

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Liveness |
| `POST` | `/api/recipes` | Create a recipe |
| `GET` | `/api/recipes` | List recipes |
| `GET` | `/api/recipes/{id}` | Get a recipe |
| `DELETE` | `/api/recipes/{id}` | Delete a recipe |
| `POST` | `/api/recipes/infer` | Click path → generalised CSS selector |
| `POST` | `/api/runs/{recipe_id}` | Run a recipe now → run stats |
| `GET` | `/api/runs` | Run history |
| `POST` | `/api/schedule` | Schedule a recipe on a cron expression |
| `GET` | `/api/schedule` | List scheduled jobs |
| `DELETE` | `/api/schedule/{recipe_id}` | Unschedule |

## Project structure

```
backend/
  app/
    main.py
    api/recipes.py  runs.py  schedule.py
    engine/
      runner.py               # one Playwright run + rate limiter
      selector_infer.py       # click path → stable CSS selector
      pagination.py           # next-link page sequencing
      output/
        __init__.py           # get_writer factory
        csv.py  json_writer.py  parquet.py  postgres.py
    workers/scheduler.py       # APScheduler wrapper
  tests/
  requirements.txt
  Dockerfile                  # built on Playwright base image
frontend/
  app/page.tsx                # recipe list/create
  app/builder/[recipeId]/page.tsx
  app/runs/page.tsx
  components/ClickToSelect.tsx  FieldList.tsx  RunHistory.tsx
  lib/api.ts
docker-compose.yml
Makefile
```

## Testing

```bash
cd backend && pip install -r requirements.txt && pip install pytest ruff httpx
pytest -q          # selector inference, pagination, output writers, endpoints
ruff check app tests
```

> Tests don't launch a browser — they cover the pure logic (selector inference, pagination sequencing, writers) and API surface. A live run needs `playwright install chromium`.

## Deployment

- **Backend**: the Dockerfile uses Microsoft's Playwright image so Chromium ships in the container. Give it `shm_size: 1gb`. Deploy to Fly.io/Render.
- **Frontend**: `npm run build` → Vercel.
- Run/recipe state is in-memory for the demo — back it with a DB table for persistence.

## Roadmap

- [ ] LLM-assisted field labelling (vision model picks fields from a screenshot)
- [ ] Distributed runs across multiple workers
- [ ] CAPTCHA-handling integrations

## License

MIT — see [LICENSE](LICENSE).
