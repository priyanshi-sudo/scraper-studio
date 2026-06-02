.PHONY: dev backend install-browser test

dev:
	docker compose up --build -d

install-browser:
	cd backend && playwright install chromium

backend:
	cd backend && uvicorn app.main:app --reload

test:
	cd backend && pytest -q
