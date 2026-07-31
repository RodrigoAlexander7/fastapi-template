.DEFAULT_GOAL := help

COMPOSE := docker compose
DEV_COMPOSE := $(COMPOSE) -f docker-compose.dev.yml
MONGO_COMPOSE := $(COMPOSE) -f docker-compose.mongo.yml
MONGO_DEV_COMPOSE := $(COMPOSE) -f docker-compose.mongo.dev.yml

.PHONY: help up down build build-dev build-prod \
	dev-up dev-down dev-logs dev-ps \
	prod-up prod-down prod-logs prod-ps \
	mongo-up mongo-down mongo-logs mongo-ps \
	mongo-dev-up mongo-dev-down mongo-dev-logs mongo-dev-ps \
	backend-test frontend-build test config-check

help: ## Show available commands.
	@awk 'BEGIN {FS = ":.*##"}; /^[a-zA-Z_-]+:.*##/ {printf "\033[36m%-22s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

up: dev-up ## Start the development PostgreSQL stack.

down: dev-down ## Stop the development PostgreSQL stack.

build: build-dev ## Build development images.

build-dev: ## Build development images.
	$(DEV_COMPOSE) build

build-prod: ## Build production images.
	$(COMPOSE) build

dev-up: ## Build and start the PostgreSQL development stack.
	$(DEV_COMPOSE) up --build

dev-down: ## Stop the PostgreSQL development stack.
	$(DEV_COMPOSE) down

dev-logs: ## Follow PostgreSQL development logs.
	$(DEV_COMPOSE) logs --follow

dev-ps: ## Show PostgreSQL development service status.
	$(DEV_COMPOSE) ps

prod-up: ## Build and start the PostgreSQL production stack.
	$(COMPOSE) up --build -d

prod-down: ## Stop the PostgreSQL production stack.
	$(COMPOSE) down

prod-logs: ## Follow PostgreSQL production logs.
	$(COMPOSE) logs --follow

prod-ps: ## Show PostgreSQL production service status.
	$(COMPOSE) ps

mongo-up: ## Build and start the MongoDB production stack.
	$(MONGO_COMPOSE) up --build -d

mongo-down: ## Stop the MongoDB production stack.
	$(MONGO_COMPOSE) down

mongo-logs: ## Follow MongoDB production logs.
	$(MONGO_COMPOSE) logs --follow

mongo-ps: ## Show MongoDB production service status.
	$(MONGO_COMPOSE) ps

mongo-dev-up: ## Build and start the MongoDB development stack.
	$(MONGO_DEV_COMPOSE) up --build

mongo-dev-down: ## Stop the MongoDB development stack.
	$(MONGO_DEV_COMPOSE) down

mongo-dev-logs: ## Follow MongoDB development logs.
	$(MONGO_DEV_COMPOSE) logs --follow

mongo-dev-ps: ## Show MongoDB development service status.
	$(MONGO_DEV_COMPOSE) ps

backend-test: ## Run the backend test suite.
	cd app/backend && uv run --frozen pytest

frontend-build: ## Build the frontend locally.
	cd app/frontend && CI=true pnpm build

test: backend-test frontend-build ## Run all local verification.

config-check: ## Validate all Compose files.
	$(COMPOSE) -f docker-compose.yml config --quiet
	$(COMPOSE) -f docker-compose.dev.yml config --quiet
	$(COMPOSE) -f docker-compose.mongo.yml config --quiet
	$(COMPOSE) -f docker-compose.mongo.dev.yml config --quiet
