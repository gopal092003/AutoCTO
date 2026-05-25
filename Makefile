# =========================================================
# AutoCTO Monorepo Makefile
# =========================================================

SHELL := /bin/bash

.DEFAULT_GOAL := help

# =========================================================
# Config
# =========================================================

PNPM := pnpm
DOCKER := docker
DOCKER_COMPOSE := docker compose
TURBO := $(PNPM) turbo
PYTHON := python3

# =========================================================
# Colors
# =========================================================

GREEN  := \033[0;32m
YELLOW := \033[1;33m
RED    := \033[0;31m
CYAN   := \033[0;36m
NC     := \033[0m

# =========================================================
# Helpers
# =========================================================

define log
	@echo -e "$(CYAN)==> $(1)$(NC)"
endef

define success
	@echo -e "$(GREEN)✔ $(1)$(NC)"
endef

define warn
	@echo -e "$(YELLOW)⚠ $(1)$(NC)"
endef

define error
	@echo -e "$(RED)✖ $(1)$(NC)"
endef

# =========================================================
# Setup
# =========================================================

install:
	$(call log,"Installing dependencies...")
	$(PNPM) install
	$(call success,"Dependencies installed")

bootstrap:
	$(call log,"Bootstrapping development environment...")
	cp -n .env.example .env || true
	$(PNPM) install
	$(call success,"Bootstrap completed")

clean:
	$(call log,"Cleaning workspace...")
	rm -rf node_modules
	rm -rf .turbo
	find . -name "dist" -type d -exec rm -rf {} +
	find . -name ".next" -type d -exec rm -rf {} +
	find . -name "coverage" -type d -exec rm -rf {} +
	find . -name "__pycache__" -type d -exec rm -rf {} +
	find . -name "*.pyc" -delete
	$(call success,"Workspace cleaned")

reset: clean
	$(call log,"Resetting workspace...")
	rm -f pnpm-lock.yaml
	$(PNPM) install
	$(call success,"Workspace reset completed")

# =========================================================
# Development
# =========================================================

dev:
	$(call log,"Starting development environment...")
	$(TURBO) run dev --parallel

dev:web:
	$(call log,"Starting frontend...")
	cd apps/web && $(PNPM) dev

dev:api:
	$(call log,"Starting API Gateway...")
	cd apps/api-gateway && uvicorn main:app --reload --host 0.0.0.0 --port 8000

dev:orchestrator:
	$(call log,"Starting orchestration engine...")
	cd apps/orchestration-engine && $(PYTHON) main.py

dev:realtime:
	$(call log,"Starting realtime server...")
	cd apps/realtime-server && $(PYTHON) main.py

# =========================================================
# Build
# =========================================================

build:
	$(call log,"Building monorepo...")
	$(TURBO) run build
	$(call success,"Build completed")

build:web:
	cd apps/web && $(PNPM) build

build:packages:
	$(TURBO) run build --filter=./packages/*

# =========================================================
# Linting & Formatting
# =========================================================

lint:
	$(call log,"Running linters...")
	$(TURBO) run lint
	$(call success,"Lint completed")

format:
	$(call log,"Formatting code...")
	$(TURBO) run format
	$(call success,"Formatting completed")

format-check:
	$(call log,"Checking formatting...")
	$(TURBO) run format:check

typecheck:
	$(call log,"Running type checks...")
	$(TURBO) run typecheck
	$(call success,"Type checks completed")

# =========================================================
# Testing
# =========================================================

test:
	$(call log,"Running tests...")
	$(TURBO) run test
	$(call success,"Tests completed")

test:e2e:
	$(call log,"Running E2E tests...")
	$(TURBO) run test:e2e

test:integration:
	$(call log,"Running integration tests...")
	$(TURBO) run test:integration

test:security:
	$(call log,"Running security tests...")
	$(TURBO) run test:security

test:load:
	$(call log,"Running load tests...")
	$(TURBO) run test:load

test:chaos:
	$(call log,"Running chaos engineering tests...")
	kubectl apply -f tests/chaos/

# =========================================================
# Security
# =========================================================

security:scan:
	$(call log,"Running security scans...")
	$(TURBO) run security:scan

security:sbom:
	$(call log,"Generating SBOM...")
	$(TURBO) run sbom

security:secrets:
	$(call log,"Scanning for secrets...")
	gitleaks detect --source . --verbose

security:deps:
	$(call log,"Auditing dependencies...")
	$(PNPM) audit

# =========================================================
# Database
# =========================================================

db:generate:
	$(call log,"Generating Prisma client...")
	$(TURBO) run db:generate

db:migrate:
	$(call log,"Running database migrations...")
	$(TURBO) run db:migrate

db:seed:
	$(call log,"Seeding database...")
	$(TURBO) run db:seed

db:reset:
	$(call warn,"Resetting database...")
	cd packages/database && npx prisma migrate reset

# =========================================================
# Docker
# =========================================================

docker:up:
	$(call log,"Starting Docker services...")
	$(DOCKER_COMPOSE) up -d
	$(call success,"Docker services started")

docker:down:
	$(call log,"Stopping Docker services...")
	$(DOCKER_COMPOSE) down

docker:restart:
	$(DOCKER_COMPOSE) restart

docker:logs:
	$(DOCKER_COMPOSE) logs -f

docker:build:
	$(call log,"Building Docker images...")
	$(TURBO) run docker:build

docker:prune:
	$(call warn,"Pruning Docker system...")
	$(DOCKER) system prune -af

# =========================================================
# Kubernetes
# =========================================================

k8s:apply:
	$(call log,"Applying Kubernetes manifests...")
	kubectl apply -k infrastructure/kubernetes/overlays/dev

k8s:delete:
	$(call log,"Deleting Kubernetes resources...")
	kubectl delete -k infrastructure/kubernetes/overlays/dev

k8s:pods:
	kubectl get pods -A

k8s:services:
	kubectl get svc -A

k8s:logs:
	kubectl logs -f deployment/api-gateway

# =========================================================
# Terraform
# =========================================================

infra:init:
	$(call log,"Initializing Terraform...")
	cd infrastructure/terraform/environments/dev && terraform init

infra:plan:
	$(call log,"Planning Terraform infrastructure...")
	cd infrastructure/terraform/environments/dev && terraform plan

infra:apply:
	$(call warn,"Applying Terraform infrastructure...")
	cd infrastructure/terraform/environments/dev && terraform apply

infra:destroy:
	$(call error,"Destroying Terraform infrastructure...")
	cd infrastructure/terraform/environments/dev && terraform destroy

# =========================================================
# Observability
# =========================================================

obs:start:
	$(call log,"Starting observability stack...")
	$(DOCKER_COMPOSE) up -d prometheus grafana loki

obs:stop:
	$(DOCKER_COMPOSE) stop prometheus grafana loki

obs:logs:
	$(DOCKER_COMPOSE) logs -f grafana prometheus loki

# =========================================================
# AI / Agents
# =========================================================

agents:test:
	$(call log,"Testing agent workflows...")
	$(TURBO) run agent:evaluate

agents:benchmark:
	$(call log,"Running agent benchmarks...")
	node data/evaluations/benchmarks/agent-speed.bench.ts

workflow:validate:
	$(call log,"Validating workflows...")
	$(TURBO) run workflow:validate

# =========================================================
# Deployment
# =========================================================

deploy:staging:
	$(call warn,"Deploying to staging...")
	$(TURBO) run deploy:staging

deploy:production:
	$(call error,"Deploying to production...")
	$(TURBO) run deploy:production

rollback:
	$(call warn,"Running rollback...")
	bash infrastructure/scripts/rollback.sh

# =========================================================
# Docs
# =========================================================

docs:
	$(call log,"Generating documentation...")
	$(TURBO) run docs

docs:serve:
	$(call log,"Serving documentation...")
	cd docs && python3 -m http.server 4000

# =========================================================
# CI Utilities
# =========================================================

ci:
	$(call log,"Running CI pipeline...")
	make lint
	make typecheck
	make test
	make build

precommit:
	$(call log,"Running pre-commit checks...")
	make format-check
	make lint
	make typecheck

# =========================================================
# Health Checks
# =========================================================

health:
	$(call log,"Running health checks...")
	curl -f http://localhost:8000/health || exit 1
	curl -f http://localhost:3000 || exit 1
	$(call success,"Health checks passed")

# =========================================================
# Help
# =========================================================

help:
	@echo ""
	@echo "================================================="
	@echo " AutoCTO Development Commands"
	@echo "================================================="
	@echo ""
	@echo "Setup"
	@echo "  make install"
	@echo "  make bootstrap"
	@echo "  make clean"
	@echo "  make reset"
	@echo ""
	@echo "Development"
	@echo "  make dev"
	@echo "  make dev:web"
	@echo "  make dev:api"
	@echo ""
	@echo "Build"
	@echo "  make build"
	@echo ""
	@echo "Testing"
	@echo "  make test"
	@echo "  make test:e2e"
	@echo "  make test:security"
	@echo ""
	@echo "Security"
	@echo "  make security:scan"
	@echo "  make security:secrets"
	@echo ""
	@echo "Infrastructure"
	@echo "  make docker:up"
	@echo "  make k8s:apply"
	@echo "  make infra:plan"
	@echo ""
	@echo "Deployment"
	@echo "  make deploy:staging"
	@echo "  make deploy:production"
	@echo ""