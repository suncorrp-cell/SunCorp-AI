# SunCorp AI

**SunCorp AI** is an AI Operating System for SEO, AI Visibility, Google Business Profile, Lead Intelligence, Tender Intelligence, and Content Engineering.

**Phase 1 (current):** Project foundation and **SAIKB** (SunCorp AI Knowledge Base) package layout only — no agents, auth, or business APIs.

## Stack

| Layer        | Technology              |
| ------------ | ----------------------- |
| Runtime      | Python 3.13             |
| API          | FastAPI                 |
| ORM          | SQLAlchemy 2.x (async)  |
| Database     | PostgreSQL 16 + pgvector |
| Driver       | asyncpg                 |

## Project structure

```
app/           # Application code (clean architecture)
knowledge/     # SAIKB domain packages
docs/          # Documentation
tests/         # Pytest suite
docker/        # DB init scripts (pgvector extension)
```

## Quick start (local)

### Prerequisites

- Python 3.13+
- PostgreSQL 16+ (optional for phase 1 — health check does not require DB)

### Setup

```bash
# Clone and enter the project
cd SunCorp-AI

# Create virtual environment
python -m venv .venv

# Activate (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Activate (Linux/macOS)
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env   # Windows
# cp .env.example .env   # Linux/macOS

# Run the API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Health check

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "application": "SunCorp AI"
}
```

## Docker Compose

Runs the API and PostgreSQL (with pgvector extension pre-enabled):

```bash
copy .env.example .env
docker compose up --build
```

API: http://localhost:8000/health

## Development

```bash
pip install -r requirements-dev.txt
pytest
ruff check app tests
```

## Phase 1 scope

- FastAPI application with `/health`
- SQLAlchemy async PostgreSQL configuration (no tables)
- pgvector-ready PostgreSQL image and init script
- Clean architecture folder layout
- SAIKB `knowledge/` domain packages

**Not included:** authentication, frontend, AI agents, business logic, migrations.

## License

Proprietary — SunCorp AI.
