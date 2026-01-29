# Contributing to System Snapshot

## Development Setup

This project uses [uv](https://github.com/astral-sh/uv) for dependency management.

### Initial Setup

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
git clone <repository-url>
cd system_snapshot

# Sync dependencies (creates .venv and installs everything)
uv sync --dev
```

### Development Workflow

```bash
# Run tests
uv run pytest tests/

# Format code
uv run black system_snapshot tests

# Lint code
uv run ruff check system_snapshot tests

# Type check
uv run mypy system_snapshot

# Run the CLI tool
uv run system_snapshot create
```

### Adding Dependencies

```bash
# Add a runtime dependency
uv add package-name

# Add a dev dependency
uv add --dev package-name

# This automatically updates pyproject.toml and uv.lock
```

### Making Changes

1. Create a feature branch
2. Make your changes
3. Run tests: `uv run pytest`
4. Format code: `uv run black .`
5. Lint code: `uv run ruff check .`
6. Commit changes
7. Push and create a pull request

### Using Make Commands

For convenience, you can use the Makefile:

```bash
make sync      # Sync dependencies
make test      # Run tests
make format    # Format code
make lint      # Lint code
make typecheck # Type check
make clean     # Clean build artifacts
```

## Project Structure

- `system_snapshot/` - Main package
  - `hardware/` - Hardware detection modules
  - `snapshot/` - Snapshot capture and comparison
  - `security/` - Cryptography modules
  - `cli/` - CLI interface
  - `utils/` - Utility functions
- `tests/` - Test files
- `pyproject.toml` - Project configuration and dependencies
- `uv.lock` - Locked dependency versions (should be committed)

## Code Style

- Follow PEP 8
- Use type hints where possible
- Format with `black` (line length: 100)
- Lint with `ruff`
- Type check with `mypy`
