# LedgerLink

**One financial truth. Every system connected.**

LedgerLink is an AI-native financial operations platform. Its initial direction is to help SaaS companies connect financial systems, normalize records, reconcile transactions, and review month-end close work with traceable evidence.

The project is being developed as a modular monolith. Financial calculations and reconciliation decisions will be deterministic; AI features will explain authorized, evidence-backed results rather than act as the system of record.

## Current implementation

- Python 3.12+ backend with FastAPI
- PostgreSQL persistence through SQLAlchemy 2.x and psycopg 3
- Alembic-managed database migrations
- Organization, user, and organization-membership models
- Database constraints for unique organization slugs, case-insensitive user emails, unique memberships, and supported membership roles
- API liveness endpoint at `GET /health`
- Database readiness endpoint at `GET /ready`
- OpenAPI documentation at `/docs`
- Pytest tests and GitHub Actions CI

Authentication, authorization enforcement, financial connectors, reconciliation, and production deployment are not implemented yet. The identity tables are a persistence foundation, not a complete authentication system.

## Local development

### 1. Create the environment file

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

The credentials in `.env.example` are for local development only. Do not reuse them in a deployed environment.

### 2. Start PostgreSQL

```powershell
docker compose up -d postgres
```

Wait until the database health check reports healthy.

### 3. Create the Python environment and install dependencies

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### 4. Apply database migrations

```powershell
python -m alembic upgrade head
```

### 5. Run the API

```powershell
python -m uvicorn ledgerlink.main:app --reload
```

- Liveness: http://127.0.0.1:8000/health
- Readiness (requires PostgreSQL): http://127.0.0.1:8000/ready
- OpenAPI UI: http://127.0.0.1:8000/docs

### 6. Run checks

```powershell
python -m pytest
python -m ruff check .
```

## Database model

- `organizations`: tenant identity and unique slug.
- `users`: global user identity with normalized, case-insensitive unique email.
- `memberships`: organization-scoped user role (`owner`, `admin`, `member`, or `viewer`).

A user can belong to multiple organizations, but only once per organization. Foreign keys cascade when an organization or user is deleted. These tables do not yet implement login, sessions, invitations, or authorization checks.

## Engineering principles

- Financial amounts will use decimal-safe representations and explicit currency codes.
- Imported records will retain source identifiers and provenance.
- Ingestion and reconciliation will be designed for idempotency.
- Tenant access will be enforced through authenticated organization membership before tenant data APIs are exposed.
- AI-generated explanations will be grounded in authorized records.
- No AI-generated result will directly mutate authoritative financial data.

## Project status

This repository is under active development. The backend now has a database and identity-model foundation, but it is not yet a production financial system. Financial data persistence, authentication, provider integrations, and reconciliation are still pending.
