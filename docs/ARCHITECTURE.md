# SunCorp AI documentation

Phase 1 covers project scaffolding and the SAIKB knowledge-base layout.

## Architecture

- **app/api** — HTTP routes (health only in phase 1)
- **app/core** — configuration and constants
- **app/database** — SQLAlchemy async engine and sessions
- **app/models** — ORM models (empty until migrations)
- **app/repositories** — data access layer
- **app/services** — application orchestration
- **app/engines** — domain processing pipelines
- **app/schemas** — Pydantic API contracts
- **knowledge/** — SAIKB domain content packages
