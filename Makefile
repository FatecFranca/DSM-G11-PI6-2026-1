.PHONY: up down train test lint

up:
	docker compose up --build -d

down:
	docker compose down

train:
	cd ai-service && python -m app.model.train

test:
	cd backend && pytest -q

lint:
	cd web && npm run lint

web:
	cd web && npm run dev
