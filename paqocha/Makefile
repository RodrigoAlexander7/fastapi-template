.DEFAULT_GOAL := help

.PHONY: help up down logs ps backend-test frontend-build test

help: ## Show available commands.
	@awk 'BEGIN {FS = ":.*##"}; /^[a-zA-Z_-]+:.*##/ {printf "\033[36m%-18s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

up: ## Build and start the complete local stack.
	docker compose up --build

down: ## Stop the local stack.
	docker compose down

logs: ## Follow logs from every service.
	docker compose logs --follow

ps: ## Show the state of local services.
	docker compose ps

backend-test: ## Run the backend test suite.
	cd app/backend && uv run --frozen pytest

frontend-build: ## Build and type-check the Next.js frontend.
	cd app/frontend && CI=true pnpm build

test: backend-test frontend-build ## Run all local verification.
