# lint-imports prints characters that the default Windows code page cannot encode.
export PYTHONUTF8 = 1

.PHONY: test test-pg lint fmt run dev-up dev-down
test:
	cd backend/core && pytest
# Same suite on PostgreSQL: needs `make dev-up` and POSTGRES_PASSWORD in the environment.
test-pg: export POSTGRES_HOST = 127.0.0.1
test-pg:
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
