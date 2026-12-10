install:
	uv sync --frozen
	npm ci

build-ui:
	mkdir -p public
	cp -r ./node_modules/@hexlet/project-devops-deploy-crud-frontend/dist/. public/

build: install build-ui

run:
	uv run --frozen uvicorn main:app --host 0.0.0.0 --port $${PORT:-8080}

dev:
	npx concurrently "make run" "npx start-hexlet-devops-deploy-crud-frontend"

test:
	uv run pytest

lint:
	uv run ruff check .
	uv run ruff format --check .

check: lint test


