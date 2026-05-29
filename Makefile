.PHONY: help dev-backend dev-frontend dev install-backend install-frontend \
        docker-up docker-down docker-build docker-logs \
        test lint format seed-kb clean

# ─── Colors ───────────────────────────────────────────────────────────────────
CYAN  := \033[0;36m
GREEN := \033[0;32m
RESET := \033[0m

help: ## Show this help message
	@echo ""
	@echo "$(CYAN)Agentic Support AI — Developer Commands$(RESET)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-22s$(RESET) %s\n", $$1, $$2}'
	@echo ""

# ─── Local Development ────────────────────────────────────────────────────────

install-backend: ## Install Python dependencies
	cd backend && pip install -r requirements.txt

install-frontend: ## Install Node dependencies
	cd frontend && npm install

install: install-backend install-frontend ## Install all dependencies

dev-backend: ## Run backend in dev mode (hot reload)
	cd backend && uvicorn app.main:app --reload --port 8000 --log-level info

dev-frontend: ## Run frontend dev server
	cd frontend && npm run dev

dev: ## Run backend + frontend concurrently (requires tmux or parallel)
	@echo "$(CYAN)Starting backend on :8000 and frontend on :5173$(RESET)"
	@(cd backend && uvicorn app.main:app --reload --port 8000) & \
	 (cd frontend && npm run dev) & \
	 wait

# ─── Docker ───────────────────────────────────────────────────────────────────

docker-build: ## Build all Docker images
	docker compose build

docker-up: ## Start all services in background
	docker compose up -d

docker-up-logs: ## Start all services with logs
	docker compose up

docker-down: ## Stop all services
	docker compose down

docker-clean: ## Stop and remove volumes
	docker compose down -v --remove-orphans

docker-logs: ## Follow all service logs
	docker compose logs -f

docker-logs-backend: ## Follow backend logs only
	docker compose logs -f backend

docker-restart-backend: ## Restart backend service
	docker compose restart backend

# ─── Knowledge Base ───────────────────────────────────────────────────────────

seed-kb: ## Seed ChromaDB knowledge base
	cd backend && python scripts/seed_kb.py seed

seed-kb-force: ## Force re-seed ChromaDB knowledge base
	cd backend && python scripts/seed_kb.py seed --force

kb-status: ## Show knowledge base stats
	cd backend && python scripts/seed_kb.py status

kb-search: ## Search knowledge base (usage: make kb-search Q="password reset")
	cd backend && python scripts/seed_kb.py search "$(Q)"

# ─── Testing ──────────────────────────────────────────────────────────────────

test: ## Run all tests
	cd backend && pytest tests/ -v

test-watch: ## Run tests in watch mode (requires pytest-watch)
	cd backend && ptw tests/ -v

test-coverage: ## Run tests with coverage report
	cd backend && pytest tests/ -v --cov=app --cov-report=html --cov-report=term

# ─── Code Quality ─────────────────────────────────────────────────────────────

lint: ## Run linters (ruff + tsc)
	cd backend && ruff check app/ tests/
	cd frontend && npx tsc --noEmit

format: ## Auto-format code (ruff + prettier)
	cd backend && ruff format app/ tests/
	cd frontend && npx prettier --write "src/**/*.{ts,tsx}"

# ─── Utilities ────────────────────────────────────────────────────────────────

clean: ## Remove compiled files and caches
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null; true
	find . -type d -name .ruff_cache -exec rm -rf {} + 2>/dev/null; true
	find . -name "*.pyc" -delete 2>/dev/null; true
	cd frontend && rm -rf dist node_modules/.vite 2>/dev/null; true
	@echo "$(GREEN)Clean done!$(RESET)"

generate-secret: ## Generate a secure SECRET_KEY
	@python3 -c "import secrets; print(secrets.token_hex(32))"

api-docs: ## Open FastAPI interactive docs in browser
	@open http://localhost:8000/api/docs 2>/dev/null || xdg-open http://localhost:8000/api/docs

app: ## Open the app in browser
	@open http://localhost:5173 2>/dev/null || xdg-open http://localhost:5173
