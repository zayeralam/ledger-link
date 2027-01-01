# LedgerLink

**One financial truth. Every system connected.**

LedgerLink is an AI-native financial operations platform. Its initial direction is to help SaaS companies connect financial systems, normalize records, reconcile transactions, and review month-end close work with traceable evidence.

The project is being developed as a modular monolith. Financial calculations and reconciliation decisions will be deterministic; AI features will explain authorized, evidence-backed results rather than act as the system of record.

## Current implementation

- Python 3.12+ backend with FastAPI
- PostgreSQL persistence through SQLAlchemy 2.x and psycopg 3
- Alembic-managed database migrations
- Organization, user, membership, and revocable authentication-session models
- Password hashing with Argon2id through pwdlib
- Opaque bearer sessions; only SHA-256 token digests are stored
- Registration, login, logout, and authenticated profile endpoints
- Organization membership checks enforced server-side
- Database constraints for unique organization slugs, case-insensitive user emails, unique memberships, and supported membership roles
- API liveness endpoint at `GET /health`
- Database readiness endpoint at `GET /ready`
- OpenAPI documentation at `/docs`
- Pytest tests and GitHub Actions CI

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

## Authentication API

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/auth/register` | Create a user and their first organization |
| POST | `/auth/login` | Verify credentials and issue a bearer token |
| POST | `/auth/logout` | Revoke the supplied bearer token |
| GET | `/auth/me` | Return the authenticated user's profile |
| GET | `/organizations` | List only organizations the authenticated user belongs to |
| GET | `/organizations/{organization_id}/membership` | Return membership only to a member of that organization |

Registration returns the created user and organization. Registration requires an organization name and slug, a full name, a valid email address, and a password of at least 12 characters. Login returns a random opaque bearer token with a 12-hour expiry. Send it in the `Authorization: Bearer <token>` header. Logout revokes that token.

## Canonical financial data

The initial canonical data layer includes:

- `external_accounts`: an organization's account identity in CSV, QuickBooks, Xero, Stripe, or manual sources.
- `financial_transactions`: normalized transaction date, description, fixed-precision decimal amount, ISO-shaped currency code, status, source record ID, and ingestion timestamp.

Source identity is unique within an organization and external account, preventing duplicate imports of the same provider record. A composite foreign key prevents a transaction from referencing an external account owned by a different organization. Monetary amounts use PostgreSQL `NUMERIC(20, 6)`; the API and model do not use binary floating-point amounts. Different currencies remain separate and are not implicitly aggregated.

The current data layer does not yet include a CSV parser/import endpoint, provider connectors, reconciliation rules, invoices, payments, or audit-event workflows.

## Database model

- `organizations`: tenant identity and unique slug.
- `users`: global user identity with normalized, case-insensitive unique email and an optional password hash.
- `memberships`: organization-scoped user role (`owner`, `admin`, `member`, or `viewer`).
- `auth_sessions`: token digest, expiry, and revocation timestamp; raw bearer tokens are not stored.

A user can belong to multiple organizations, but only once per organization. The organization membership endpoint verifies the authenticated user's membership against the requested organization ID and returns 404 when no membership exists.

## Security boundaries

The current authentication foundation does not yet include MFA, email verification, password reset, invitation flows, login rate limiting, automated expired-session cleanup, or a complete role-permission matrix. Organization membership is enforced on the membership endpoint; future tenant data endpoints must use the same server-side authorization boundary. Do not expose financial data routes until tenant authorization tests cover every operation.

This backend is not yet a production financial system. Production deployment requires additional security controls, operational monitoring, backup/restore validation, and an independent security review.

## Engineering principles

- Financial amounts will use decimal-safe representations and explicit currency codes.
- Imported records will retain source identifiers and provenance.
- Ingestion and reconciliation will be designed for idempotency.
- Tenant access will be enforced through authenticated organization membership before tenant data APIs are exposed.
- AI-generated explanations will be grounded in authorized records.
- No AI-generated result will directly mutate authoritative financial data.

## Project status

The repository is under active development. The backend now has database, identity, and initial authentication foundations. Financial data persistence, provider integrations, reconciliation, and production deployment are still pending.
