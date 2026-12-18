# lint-imports prints characters that the default Windows code page cannot encode.
export PYTHONUTF8 = 1

.PHONY: test test-pg schema docs lint fmt run dev-up dev-down
test:
	cd backend/core && pytest
# Same suite on PostgreSQL: needs `make dev-up` and POSTGRES_PASSWORD in the environment.
test-pg: export POSTGRES_HOST = 127.0.0.1
test-pg:
	cd backend/core && pytest
# Regenerates the published API contract.
schema:
	cd backend/core && python manage.py spectacular --settings config.settings.test --validate --fail-on-warn --file ../../docs/api/openapi.yaml
# Rebuilds the HTML schedule from CRONOGRAMA.md.
docs:
	python scripts/build_cronograma.py
lint:
	cd backend/core && ruff check . ../../scripts && lint-imports
	python scripts/build_cronograma.py --check
fmt:
	cd backend/core && ruff format .
run:
	cd backend/core && python manage.py runserver
dev-up:
	docker compose -f docker/compose.dev.yml up -d
dev-down:
	docker compose -f docker/compose.dev.yml down
