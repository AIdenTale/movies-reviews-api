# Movies Review API - Makefile

.PHONY: help install dev prod test clean lint format docker-build docker-dev docker-prod docker-clean

# Default target
help:
	@echo "Movies Review API - Available commands:"
	@echo ""
	@echo "Development:"
	@echo "  install          Install dependencies"
	@echo "  dev              Run development server"
	@echo "  test             Run tests"
	@echo "  lint             Run linting"
	@echo "  format           Format code"
	@echo ""
	@echo "Docker Development:"
	@echo "  docker-dev       Start development environment with Docker"
	@echo "  docker-dev-logs  Show logs from development containers"
	@echo "  docker-dev-stop  Stop development containers"
	@echo ""
	@echo "Docker Production:"
	@echo "  docker-prod      Start production environment with Docker"
	@echo "  docker-prod-logs Show logs from production containers"
	@echo "  docker-prod-stop Stop production containers"
	@echo ""
	@echo "Docker Management:"
	@echo "  docker-build     Build Docker images"
	@echo "  docker-clean     Clean Docker containers and images"
	@echo "  docker-prune     Remove unused Docker resources"
	@echo ""
	@echo "Database:"
	@echo "  db-init          Initialize database with schema"
	@echo "  db-reset         Reset database (WARNING: destroys data)"
	@echo ""
	@echo "Utilities:"
	@echo "  clean            Clean temporary files"
	@echo "  logs             Show application logs"

# Development setup
install:
	@echo "Installing dependencies..."
	pip install --upgrade pip
	pip install -r requirements.txt
	@echo "Dependencies installed successfully!"

dev:
	@echo "Starting development server..."
	python run.py

test:
	@echo "Running tests..."
	pytest tests/ -v --asyncio-mode=auto

lint:
	@echo "Running linting..."
	flake8 app/ --max-line-length=88 --extend-ignore=E203,W503
	black --check app/
	isort --check-only app/

format:
	@echo "Formatting code..."
	black app/
	isort app/
	@echo "Code formatted successfully!"

# Docker Development
docker-dev:
	@echo "Starting development environment..."
	docker-compose -f docker-compose.dev.yaml up -d
	@echo "Development environment started!"
	@echo "API: http://localhost:8000"
	@echo "pgAdmin: http://localhost:5050 (admin@movies.com / admin123)"
	@echo "Redis Commander: http://localhost:8081 (admin / admin123)"
	@echo "Mailhog: http://localhost:8025"
	@echo "Jupyter: http://localhost:8888 (token: movies-dev)"

docker-dev-logs:
	docker-compose -f docker-compose.dev.yaml logs -f

docker-dev-stop:
	@echo "Stopping development environment..."
	docker-compose -f docker-compose.dev.yaml down
	@echo "Development environment stopped!"

# Docker Production
docker-prod:
	@echo "Starting production environment..."
	docker-compose up -d --build
	@echo "Production environment started!"
	@echo "API: http://localhost:8000"
	@echo "Nginx: http://localhost:80"

docker-prod-logs:
	docker-compose logs -f

docker-prod-stop:
	@echo "Stopping production environment..."
	docker-compose down
	@echo "Production environment stopped!"

# Docker Management
docker-build:
	@echo "Building Docker images..."
	docker-compose build --no-cache
	docker-compose -f docker-compose.dev.yaml build --no-cache
	@echo "Docker images built successfully!"

docker-clean:
	@echo "Cleaning Docker containers and images..."
	docker-compose down -v --remove-orphans
	docker-compose -f docker-compose.dev.yaml down -v --remove-orphans
	docker system prune -f
	@echo "Docker cleanup completed!"

docker-prune:
	@echo "Removing unused Docker resources..."
	docker system prune -af --volumes
	@echo "Docker prune completed!"

# Database Management
db-init:
	@echo "Initializing database..."
	@if [ -f "init.sql" ]; then \
		docker-compose exec postgres psql -U admin -d movies_review -f /docker-entrypoint-initdb.d/init.sql; \
		echo "Database initialized successfully!"; \
	else \
		echo "ERROR: init.sql not found!"; \
	fi

db-reset:
	@echo "WARNING: This will destroy all data in the database!"
	@read -p "Are you sure? (y/N): " confirm && [ "$$confirm" = "y" ] || exit 1
	docker-compose exec postgres psql -U admin -c "DROP DATABASE IF EXISTS movies_review;"
	docker-compose exec postgres psql -U admin -c "CREATE DATABASE movies_review;"
	$(MAKE) db-init
	@echo "Database reset completed!"

# Utilities
clean:
	@echo "Cleaning temporary files..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type f -name ".coverage" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	@echo "Cleanup completed!"

logs:
	@echo "Showing application logs..."
	@if [ -f "app.log" ]; then \
		tail -f app.log; \
	else \
		echo "No log file found. Use docker-dev-logs or docker-prod-logs for Docker logs."; \
	fi

# Testing shortcuts
test-api:
	@echo "Running API tests..."
	pytest tests/test_api/ -v --asyncio-mode=auto

test-models:
	@echo "Running model tests..."
	pytest tests/test_models/ -v --asyncio-mode=auto

test-coverage:
	@echo "Running tests with coverage..."
	pytest --cov=app --cov-report=html --cov-report=term-missing tests/ -v --asyncio-mode=auto
	@echo "Coverage report generated in htmlcov/index.html"

# Security
security-check:
	@echo "Running security checks..."
	bandit -r app/ -f json -o security-report.json
	safety check --json --output security-deps.json
	@echo "Security check completed!"

# Deployment helpers
deploy-check:
	@echo "Pre-deployment checks..."
	$(MAKE) lint
	$(MAKE) test
	$(MAKE) security-check
	@echo "All checks passed! Ready for deployment."

# Development tools
shell:
	@echo "Starting development shell..."
	docker-compose -f docker-compose.dev.yaml exec api /bin/bash

db-shell:
	@echo "Starting database shell..."
	docker-compose exec postgres psql -U admin -d movies_review

redis-cli:
	@echo "Starting Redis CLI..."
	docker-compose exec redis redis-cli

# Backup and restore
backup:
	@echo "Creating database backup..."
	docker-compose exec postgres pg_dump -U admin movies_review > backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "Backup created successfully!"

restore:
	@echo "Restoring database from backup..."
	@read -p "Enter backup filename: " backup_file; \
	if [ -f "$$backup_file" ]; then \
		docker-compose exec -T postgres psql -U admin movies_review < $$backup_file; \
		echo "Database restored successfully!"; \
	else \
		echo "ERROR: Backup file not found!"; \
	fi
