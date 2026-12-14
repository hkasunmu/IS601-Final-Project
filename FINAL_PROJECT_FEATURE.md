# IS601 Final Project - Advanced Reports Feature

This upgrade builds on the existing Module 14 BREAD application.

## What was added
- New authenticated endpoint: `GET /reports/summary`
- User-specific reporting from PostgreSQL, using SQLAlchemy
- Total calculations, average first/second operand, average result, most common operation, and counts per operation
- Dashboard report card with a bar visualization that updates after creating, editing, and deleting calculations
- Unit tests, FastAPI/database integration tests, and Playwright browser tests
- No database schema migration is necessary: all reports use existing calculation rows

## Running the application
From the project root, with Docker Desktop running and a configured `.env` file:

```bash
docker compose up -d --build
```

App: http://localhost:8002/dashboard.html
API docs: http://localhost:8002/docs

## Running tests
```bash
docker compose exec app python -m pytest -v
```

The integration and E2E tests need the running Docker Compose database/application.
The Playwright tests need the Chromium browser installed in the container (the existing Dockerfile handles this).

## Security
All report requests require a valid JWT. The SQLAlchemy query restricts calculations to the current authenticated user's `user_id`. No passwords or tokens are included in report responses.

## Docker Hub and CI/CD
Docker Hub repository: https://hub.docker.com/r/hkasunmu/is601-module14
GitHub Actions: https://github.com/hkasunmu/IS601-Module-14/actions
GitHub repository: https://github.com/hkasunmu/IS601-Module-14

**Verification required:** Capture screenshots of the new report, a passing complete test run, a green GitHub Actions run, and Docker Hub's newest pushed tag. Do not state that tests or deployment passed until you verify them.
