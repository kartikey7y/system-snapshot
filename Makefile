.PHONY: install install-dev sync lock test clean format lint typecheck run

# Sync dependencies (install package and dependencies)
sync:
	uv sync

# Sync with dev dependencies
install-dev:
	uv sync --dev

# Generate lock file
lock:
	uv lock

# Run tests
test:
	uv run pytest tests/

# Run the CLI tool
run:
	uv run system_snapshot

# Clean build artifacts
clean:
	rm -rf build/ dist/ *.egg-info .pytest_cache .coverage htmlcov/ .venv
	find . -type d -name __pycache__ -exec rm -r {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

# Format code
format:
	uv run black system_snapshot tests

# Lint code
lint:
	uv run ruff check system_snapshot tests

# Type check
typecheck:
	uv run mypy system_snapshot

# Add a dependency
add:
	@echo "Usage: make add PACKAGE=package-name"
	@if [ -z "$(PACKAGE)" ]; then echo "Error: PACKAGE is required"; exit 1; fi
	uv add $(PACKAGE)

# Add a dev dependency
add-dev:
	@echo "Usage: make add-dev PACKAGE=package-name"
	@if [ -z "$(PACKAGE)" ]; then echo "Error: PACKAGE is required"; exit 1; fi
	uv add --dev $(PACKAGE)

# Remove a dependency
remove:
	@echo "Usage: make remove PACKAGE=package-name"
	@if [ -z "$(PACKAGE)" ]; then echo "Error: PACKAGE is required"; exit 1; fi
	uv remove $(PACKAGE)

# Show dependency tree
tree:
	uv tree

# Update dependencies
update:
	uv lock --upgrade
