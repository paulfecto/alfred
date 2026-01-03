# Alfred - Build Automation
# All commands run in containers - no local dependencies required

.PHONY: help dev prod down logs logs-backend logs-frontend build rebuild clean status shell shell-frontend health scrape test lint format restart

# Colors
GREEN  := \033[0;32m
YELLOW := \033[0;33m
CYAN   := \033[0;36m
RESET  := \033[0m

help: ## Show this help
	@echo ""
	@echo "$(CYAN)Alfred - Available Commands$(RESET)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-15s$(RESET) %s\n", $$1, $$2}'
	@echo ""

# ============================================================================
# Development
# ============================================================================

dev: ## Start development environment
	@echo "$(CYAN)Starting development environment...$(RESET)"
	docker compose -f docker-compose.dev.yml up --build -d
	@echo ""
	@echo "$(GREEN)Services started:$(RESET)"
	@echo "  Frontend: http://localhost:5174"
	@echo "  Backend:  http://localhost:8001"
	@echo "  Health:   http://localhost:8001/health"

dev-attach: ## Start dev environment with logs attached
	docker compose -f docker-compose.dev.yml up --build

restart: ## Restart development containers
	@echo "$(CYAN)Restarting containers...$(RESET)"
	docker compose -f docker-compose.dev.yml restart
	@echo "$(GREEN)Containers restarted.$(RESET)"

rebuild: ## Rebuild and restart containers (no cache)
	@echo "$(CYAN)Rebuilding containers from scratch...$(RESET)"
	docker compose -f docker-compose.dev.yml down
	docker compose -f docker-compose.dev.yml build --no-cache
	docker compose -f docker-compose.dev.yml up -d
	@echo "$(GREEN)Rebuild complete.$(RESET)"

# ============================================================================
# Production
# ============================================================================

prod: ## Start production environment
	@echo "$(CYAN)Starting production environment...$(RESET)"
	docker compose up --build -d
	@echo ""
	@echo "$(GREEN)Services started:$(RESET)"
	@echo "  Frontend: http://localhost:3000"
	@echo "  Backend:  http://localhost:8000"

prod-build: ## Build production images only
	docker compose build

# ============================================================================
# Container Management
# ============================================================================

down: ## Stop all containers
	@echo "$(YELLOW)Stopping containers...$(RESET)"
	-docker compose -f docker-compose.dev.yml down 2>/dev/null
	-docker compose down 2>/dev/null
	@echo "$(GREEN)Containers stopped.$(RESET)"

clean: ## Stop containers and remove images/volumes
	@echo "$(YELLOW)Cleaning up containers, images, and volumes...$(RESET)"
	-docker compose -f docker-compose.dev.yml down --rmi local -v 2>/dev/null
	-docker compose down --rmi local -v 2>/dev/null
	-docker system prune -f
	@echo "$(GREEN)Cleanup complete.$(RESET)"

clean-all: ## Full cleanup including all Docker cache
	@echo "$(YELLOW)Full Docker cleanup...$(RESET)"
	-docker compose -f docker-compose.dev.yml down --rmi all -v 2>/dev/null
	-docker compose down --rmi all -v 2>/dev/null
	-docker system prune -af --volumes
	@echo "$(GREEN)Full cleanup complete.$(RESET)"

status: ## Show container status
	@echo "$(CYAN)Container Status:$(RESET)"
	@docker compose -f docker-compose.dev.yml ps 2>/dev/null || docker compose ps 2>/dev/null || echo "No containers running"

# ============================================================================
# Logs
# ============================================================================

logs: ## Follow all container logs
	docker compose -f docker-compose.dev.yml logs -f 2>/dev/null || docker compose logs -f

logs-backend: ## Follow backend logs only
	docker compose -f docker-compose.dev.yml logs -f backend 2>/dev/null || docker compose logs -f backend

logs-frontend: ## Follow frontend logs only
	docker compose -f docker-compose.dev.yml logs -f frontend 2>/dev/null || docker compose logs -f frontend

# ============================================================================
# Shell Access
# ============================================================================

shell: ## Open backend shell
	@docker compose -f docker-compose.dev.yml exec backend /bin/bash 2>/dev/null || \
		docker compose -f docker-compose.dev.yml exec backend /bin/sh

shell-frontend: ## Open frontend shell
	@docker compose -f docker-compose.dev.yml exec frontend /bin/sh

# ============================================================================
# Health & Monitoring
# ============================================================================

health: ## Check API health status
	@echo "$(CYAN)Checking services health...$(RESET)"
	@echo ""
	@echo "Backend:"
	@curl -sf http://localhost:8001/health | python3 -m json.tool 2>/dev/null || \
		curl -sf http://localhost:8000/health | python3 -m json.tool 2>/dev/null || \
		echo "  $(YELLOW)Not responding$(RESET)"
	@echo ""
	@echo "Frontend:"
	@curl -sf http://localhost:5174 > /dev/null && echo "  $(GREEN)OK$(RESET)" || \
		curl -sf http://localhost:3000 > /dev/null && echo "  $(GREEN)OK$(RESET)" || \
		echo "  $(YELLOW)Not responding$(RESET)"

# ============================================================================
# Data Operations
# ============================================================================

scrape: ## Trigger manual data refresh (requires ADMIN_API_KEY)
	@if [ -z "$$ADMIN_API_KEY" ]; then \
		echo "$(YELLOW)Error: ADMIN_API_KEY not set$(RESET)"; \
		echo "Usage: ADMIN_API_KEY=your-key make scrape"; \
		exit 1; \
	fi
	@echo "$(CYAN)Triggering data refresh...$(RESET)"
	@curl -s -X POST http://localhost:8001/api/refresh \
		-H "X-API-Key: $$ADMIN_API_KEY" | python3 -m json.tool

# ============================================================================
# Testing & Quality (all run in containers)
# ============================================================================

test: ## Run backend tests in container
	@echo "$(CYAN)Running backend tests...$(RESET)"
	docker compose -f docker-compose.dev.yml exec backend pytest tests/ -v

test-cov: ## Run tests with coverage report
	@echo "$(CYAN)Running tests with coverage...$(RESET)"
	docker compose -f docker-compose.dev.yml exec backend pytest tests/ -v --cov=. --cov-report=term-missing

lint: ## Run linters in containers
	@echo "$(CYAN)Linting backend...$(RESET)"
	docker compose -f docker-compose.dev.yml exec backend ruff check .
	@echo ""
	@echo "$(CYAN)Linting frontend...$(RESET)"
	docker compose -f docker-compose.dev.yml exec frontend npm run lint

lint-fix: ## Fix linting issues automatically
	@echo "$(CYAN)Fixing backend lint issues...$(RESET)"
	docker compose -f docker-compose.dev.yml exec backend ruff check --fix .
	@echo ""
	@echo "$(CYAN)Fixing frontend lint issues...$(RESET)"
	docker compose -f docker-compose.dev.yml exec frontend npm run lint -- --fix

format: ## Format code in containers
	@echo "$(CYAN)Formatting backend...$(RESET)"
	docker compose -f docker-compose.dev.yml exec backend ruff format .
	@echo ""
	@echo "$(CYAN)Formatting frontend...$(RESET)"
	docker compose -f docker-compose.dev.yml exec frontend npm run format

format-check: ## Check code formatting
	@echo "$(CYAN)Checking backend formatting...$(RESET)"
	docker compose -f docker-compose.dev.yml exec backend ruff format --check .
	@echo ""
	@echo "$(CYAN)Checking frontend formatting...$(RESET)"
	docker compose -f docker-compose.dev.yml exec frontend npm run format:check

typecheck: ## Run TypeScript type checking
	@echo "$(CYAN)Running TypeScript type check...$(RESET)"
	docker compose -f docker-compose.dev.yml exec frontend npx tsc --noEmit

# ============================================================================
# Utilities
# ============================================================================

ps: ## Alias for status
	@$(MAKE) status

up: ## Alias for dev
	@$(MAKE) dev

stop: ## Alias for down
	@$(MAKE) down

.DEFAULT_GOAL := help
