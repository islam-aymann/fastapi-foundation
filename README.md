# Core

A production-ready FastAPI foundation project with PostgreSQL, SQLAlchemy, and Docker support. Built with modern async patterns and best practices for scalable API development.

## Features

- **FastAPI**: Modern, fast web framework for building APIs
- **Async PostgreSQL**: SQLAlchemy 2.0+ with async support using psycopg3
- **Database Migrations**: Alembic for schema version control
- **Docker Support**: PostgreSQL and pgAdmin via Docker Compose
- **Environment Configuration**: Separate development and production settings
- **Type Safety**: Full type hints throughout the codebase
- **Modular Architecture**: Clean separation of concerns with layered architecture

## Tech Stack

- **Framework**: FastAPI 0.128.0+
- **Database**: PostgreSQL 18 (Alpine)
- **ORM**: SQLAlchemy 2.0+ (async)
- **Migrations**: Alembic 1.13.0+
- **Validation**: Pydantic 2.0+ with pydantic-settings
- **Authentication**: PyJWT with cryptography
- **Package Manager**: uv
- **Python**: 3.13+

## Quick Start

### Prerequisites

- Python 3.13+
- Docker and Docker Compose
- uv (Python package installer)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd core
```

2. Copy environment template and configure:
```bash
cp .env.example .env
# Edit .env with your settings
```

3. Generate a secret key:
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Add to .env as SECRET_KEY
```

4. Install dependencies:
```bash
# For development (includes dev tools + binary postgres)
make install
# OR: uv sync --extra postgres-binary

# For production (no dev tools, C postgres for performance)
make install-prod
# OR: uv sync --extra postgres-c --no-dev
```

5. Start Docker services:
```bash
make up
```

6. Run database migrations:
```bash
make upgrade
```

7. Start the development server:
```bash
make dev
```

The API will be available at http://localhost:8000

## Development Commands

### Makefile Shortcuts

```bash
make install     # Install dependencies for development
make install-prod # Install dependencies for production
make up          # Start Docker containers
make down        # Stop Docker containers
make destroy     # Stop containers and remove volumes
make shell       # Access PostgreSQL shell
make migrate     # Create new migration: make migrate m="message"
make upgrade     # Apply migrations
make dev         # Run development server with auto-reload
make test        # Run all tests
make cov         # Run tests with coverage report
make lint        # Run linter with auto-fix
make format      # Format code
make check       # Check code without fixing (for CI/CD)
make qa          # Run full QA suite
```

### Manual Commands

```bash
# Install dependencies
uv sync

# Add a new package
uv add <package-name>

# Add a dev dependency
uv add --dev <package-name>

# Run the server
uv run uvicorn app.main:app --reload

# Create a migration
uv run alembic revision --autogenerate -m "description"

# Apply migrations
uv run alembic upgrade head

# Rollback migration
uv run alembic downgrade -1
```

## Testing

This project uses pytest with comprehensive async support and fixtures.

### Running Tests

```bash
make test          # Run all tests
make cov           # Run with coverage report
uv run pytest -v   # Run with verbose output
```

**Note on Coverage**: The project uses a specialized coverage configuration (`--concurrency=thread,greenlet`) that properly tracks async SQLAlchemy operations. This fixes a common issue where coverage.py loses tracking after async database calls.

### Test Features

- **Automatic database setup/teardown** - Test database created/destroyed per session
- **Transaction rollback** - Fast test isolation (default, no disk I/O)
- **Persist mode** - Optional `@pytest.mark.persist` for debugging (commits to DB)
- **Realistic test data** - Polyfactory with Faker for data generation
- **HTTP client fixtures** - Pre-configured authenticated clients

### Available Fixtures

- `db` - Database session (auto rollback or persist mode)
- `client` - Authenticated HTTP client (default for protected endpoints)
- `anonymous_client` - Unauthenticated HTTP client (for public endpoints)
- `test_user` / `inactive_user` - Pre-created test users
- `auth_headers` - Authentication headers for manual use

### Test Markers

The project uses a single functional marker:

```python
@pytest.mark.persist      # Persist data to DB for debugging (uses TRUNCATE cleanup)
```

**Note**: Test organization is handled by file structure (`tests/app/routers/` for E2E tests, `tests/app/services/` for unit tests, etc.) rather than decorative markers.

## Code Quality

This project uses Ruff for linting and formatting, with pre-commit hooks for automatic checks.

### QA Commands

```bash
make lint      # Run linter with auto-fix
make format    # Format all code
make check     # Check without modifying files (for CI/CD)
make qa        # Run full pre-commit suite
```

### Pre-commit Hooks

Hooks run automatically on `git commit`:
- Ruff linter (with auto-fix)
- Ruff formatter
- Trailing whitespace removal
- End-of-file fixes
- YAML/TOML validation
- Private key detection

If hooks fail:
1. Review the changes made by auto-fixes
2. Stage the fixes: `git add -u`
3. Commit again: `git commit -m "message"`

Run manually: `uv run pre-commit run --all-files`

## Project Structure

```
core/
├── app/
│   ├── main.py              # Application entry point
│   ├── routers/             # API route handlers
│   ├── schemas/             # Pydantic models for validation
│   ├── models/              # Database models (ORM)
│   ├── services/            # Business logic layer
│   ├── selectors/           # Data retrieval/query layer
│   ├── dependencies/        # Dependency injection functions
│   ├── databases/           # Database connection and session
│   ├── integrations/        # External service integrations
│   └── utils/               # Shared utility functions
├── tests/
│   ├── conftest.py         # Test fixtures and configuration
│   ├── utils.py            # Test utilities
│   ├── factories/          # Test data factories
│   └── app/                # Test files (mirrors app structure)
├── config/                  # Application configuration
│   ├── base.py             # Base settings
│   ├── development.py      # Development settings
│   ├── production.py       # Production settings
│   └── test.py             # Test settings
├── alembic/                # Database migrations
├── compose.yml             # Docker Compose configuration
├── Makefile               # Common development commands
├── pyproject.toml         # Project dependencies
└── .env.example           # Environment variables template
```

## Architecture

The project follows a **layered architecture** pattern:

### Data Flow
```
Request → Router → Service → Selector/Integration → Database/External API
                 ↓
              Schema validation
```

### Layer Responsibilities

- **Routers** (`app/routers/`): Define API endpoints, handle HTTP requests/responses
- **Schemas** (`app/schemas/`): Pydantic models for request validation and response serialization
- **Services** (`app/services/`): Business logic, orchestration, and coordination
- **Selectors** (`app/selectors/`): Data retrieval and database queries
- **Models** (`app/models/`): Database models and schema definitions
- **Dependencies** (`app/dependencies/`): FastAPI dependency injection (auth, sessions, etc.)
- **Integrations** (`app/integrations/`): External API clients and third-party services
- **Utils** (`app/utils/`): Pure utility functions with no business logic

## Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Application Settings
ENVIRONMENT=development
APP_NAME="Core"
VERSION=0.1.0
SECRET_KEY=your-secret-key-here

# Database Settings (double underscore for nested settings)
DB__HOST=localhost
DB__PORT=5432
DB__USERNAME=postgres
DB__PASSWORD=password
DB__NAME=core

# Database Configuration
DB__ECHO=false
DB__POOL_SIZE=5
DB__MAX_OVERFLOW=10
```

## Docker Services

### PostgreSQL
- **Port**: 5432
- **Container**: `{directory_name}_postgres_1` (auto-generated)
- **Volume**: postgres_data (persistent)

### pgAdmin
- **URL**: http://localhost:5050
- **Container**: `{directory_name}_pgadmin_1` (auto-generated)
- **Default credentials**: Set in compose.yml

**Note**: Container names are automatically generated by Docker Compose based on your directory name, preventing conflicts when running multiple projects.

## Database Configuration

### Connection String Format
```
postgresql+psycopg://user:password@host:port/database
```

### Psycopg3 Variants
- **Development**: `psycopg[binary]` - Pure Python, easier installation
- **Production**: `psycopg[c]` - C implementation, better performance
- **Docker**: `psycopg[c]` - Recommended for containerized deployments

## Development Guidelines

### Import Pattern
Always use absolute imports:
```python
from app.databases.core import engine
from config import settings
```

### Database Access
Never query the database directly in routers. Use selectors:
```python
@router.get("/users/{user_id}")
async def get_user(user_id: int, session: SessionDep):
    user = await user_selector.get_by_id(session, user_id)
    return user
```

### Type Hints
Always include complete type hints:
```python
async def get_user(user_id: int, session: SessionDep) -> User | None:
    return await user_selector.get_by_id(session, user_id)
```

### Dependency Injection
Use FastAPI's dependency injection with type aliases:
```python
SessionDep = Annotated[AsyncSession, Depends(get_db)]
```

## API Documentation

Once the server is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## License

[Add your license here]

## Contributing

[Add contributing guidelines here]
