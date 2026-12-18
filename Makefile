# lint-imports prints characters that the default Windows code page cannot encode.
export PYTHONUTF8 = 1

.PHONY: test lint fmt run dev-up dev-down
test:
	cd backend/core && pytest
lint:
	cd backend/core && ruff check . && lint-imports
fmt:
	cd backend/core && ruff format .
run:
	cd backend/core && python manage.py runserver
dev-up:
	docker compose -f docker/compose.dev.yml up -d
dev-down:
	docker compose -f docker/compose.dev.yml down
