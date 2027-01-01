# LedgerLink

**One financial truth. Every system connected.**

LedgerLink is an AI-native financial operations platform. Its initial direction is to help SaaS companies connect financial systems, normalize records, reconcile transactions, and review month-end close work with traceable evidence.

The project is being developed as a modular monolith. Financial calculations and reconciliation decisions will be deterministic; AI features will explain authorized, evidence-backed results rather than act as the system of record.

## Current implementation

- Python 3.12+ backend
- FastAPI application
- Operational liveness endpoint at `GET /health`
- OpenAPI documentation at `/docs`
- Automated API tests with pytest

The health endpoint reports process liveness only. It does not claim that a database or other external dependency is ready.

## Local development

Create and activate a virtual environment, then install the project with development dependencies.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### macOS / Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Run the API

```bash
python -m uvicorn ledgerlink.main:app --reload
```

- Health: http://127.0.0.1:8000/health
- OpenAPI UI: http://127.0.0.1:8000/docs

## Run checks

```bash
python -m pytest
python -m ruff check .
```

## Project structure

```text
src/
  ledgerlink/
    api/
      routes/
        health.py
    main.py
tests/
  test_health.py
docs/
  PRODUCT_REQUIREMENTS.md
  ARCHITECTURE.md
  SECURITY.md
```

## Engineering principles

- Financial amounts will use decimal-safe representations and explicit currency codes.
- Imported records will retain source identifiers and provenance.
- Ingestion and reconciliation will be designed for idempotency.
- Tenant access will be enforced by authenticated organization membership.
- AI-generated explanations will be grounded in authorized records.
- No AI-generated result will directly mutate authoritative financial data.

## Project status

This repository is under active development. The current backend foundation is not yet a production financial system and does not yet include database persistence, authentication, financial connectors, or reconciliation.
