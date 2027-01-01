# LedgerLink — Initial System Architecture

## Architectural goals
Prioritize financial correctness, tenant isolation, source traceability, idempotent ingestion, and explainable automation. Begin with a modular monolith; extract services only when measured scale or team boundaries justify it.

## Components
1. Web application: authenticated finance workspace and review UI.
2. API application: organization, integration, financial data, reconciliation, and reporting APIs.
3. Connector adapters: provider authentication, pagination, rate limits, webhook verification, and mapping.
4. Ingestion pipeline: validation, deduplication, normalization, and retry handling.
5. Canonical data layer: normalized financial records with source provenance.
6. Reconciliation engine: deterministic, versioned matching rules.
7. Intelligence layer: retrieval and explanation over authorized, precomputed financial facts.
8. Audit and observability: append-only business event history, metrics, traces, and alerts.

## Proposed technology
| Concern | Initial choice |
|---|---|
| Backend | Python 3.12+ and FastAPI |
| Validation | Pydantic |
| Database | PostgreSQL |
| ORM and migrations | SQLAlchemy 2.x and Alembic |
| Background work | Worker process; evaluate Celery and Redis |
| Frontend | TypeScript and Next.js |
| API contract | OpenAPI |
| Tests | Pytest and frontend tests appropriate to the selected UI stack |
| Local environment | Docker Compose |
| Observability | Structured logs and OpenTelemetry-compatible traces/metrics |

These are proposed choices, not evidence of implemented dependencies. Pin supported versions when manifests are introduced.

## Data flow
1. User authorizes an integration through the provider's supported OAuth flow.
2. Credentials are stored through dedicated secret handling, never ordinary logs.
3. Scheduled or webhook-triggered sync creates an ingestion job.
4. Connector fetches provider records with pagination and rate-limit handling.
5. Input is validated and mapped into versioned canonical schemas.
6. Idempotency keys and provider identifiers prevent duplicate ingestion.
7. Canonical records are committed transactionally with source provenance.
8. Reconciliation jobs evaluate eligible records using versioned deterministic rules.
9. Results, unresolved exceptions, and evidence references are persisted.
10. UI presents results for human review.
11. Intelligence layer may summarize authorized results but cannot mutate authoritative financial state.

## Financial data principles
- Represent monetary values with fixed-precision decimal types and explicit currency codes.
- Never aggregate different currencies without an explicit conversion policy and recorded exchange-rate provenance.
- Preserve provider identifiers and source timestamps.
- Separate source facts, normalized facts, and derived calculations.
- Store rule/version and input references for material derived results.
- Define transaction lifecycle and correction semantics before write paths.
- Use database constraints and transactions to enforce uniqueness and consistency.

## Initial canonical transaction schema

The first financial persistence increment contains:

- `external_accounts`: source system, external account identifier, display name, optional account type, organization scope, and creation time.
- `financial_transactions`: organization and external-account scope, external record identifier, transaction date, description, `NUMERIC(20, 6)` amount, currency code, status, optional source timestamp, and ingestion/creation timestamps.

A unique constraint on organization, external account, and external record ID provides a database-level idempotency boundary for imported records. A composite foreign key binds each transaction to an external account in the same organization. The schema does not store raw provider payloads by default. Provider-specific mapping, CSV parsing, ingestion batches, reconciliation, and currency conversion are separate future increments.

## Multi-tenancy
Every tenant-owned record must carry an organization scope or be reachable only through a tenant-scoped parent with enforced constraints.
- Resolve tenant context from authenticated membership, never an untrusted request field alone.
- Enforce tenant scope at repository/query boundaries.
- Consider PostgreSQL Row-Level Security as defense in depth.
- Test cross-tenant access for every resource type.
- Scope caches, background jobs, object storage paths, and audit queries by tenant.
- Revalidate tenant ownership in worker jobs.

## Reliability
- Use idempotency keys for provider events and ingestion jobs.
- Apply bounded retries with exponential backoff and jitter for transient failures.
- Respect provider rate limits and retry-after headers.
- Route exhausted jobs to a dead-letter/review queue with safe diagnostics.
- Use transactional outbox patterns when database state and asynchronous publication must remain consistent.
- Verify webhook signatures and tolerate duplicate/out-of-order delivery.
- Support recovery from partial syncs without corrupting reconciliation state.

## AI boundaries
- Retrieve only data the current user is authorized to access.
- Supply structured, bounded evidence to the model.
- Keep calculations in deterministic application code.
- Require evidence references for factual financial claims.
- Label estimates and hypotheses.
- Validate model output against schemas.
- Treat provider data and imported text as untrusted input.
- Do not allow model output to execute SQL, call arbitrary tools, or post ledger changes.
- Log model/provider metadata and evidence references without unnecessarily logging sensitive payloads.

## API direction
Use versioned REST endpoints under /api/v1. Candidate resource groups: organizations, memberships, integrations, sync-runs, transactions, invoices, payments, reconciliation-runs, exceptions, close-periods, and audit-events.

Use pagination, explicit filtering, stable error schemas, request correlation IDs, and idempotency support for retryable mutation endpoints. Specify final request/response contracts before implementation.

## Deployment direction
Begin with a single deployable API, a worker process, PostgreSQL, and queue/cache infrastructure. Separate local, staging, and production environments. Introduce infrastructure-as-code before production customer data is stored.

## Decisions deferred
Microservices extraction, event streaming, data warehouse, cloud provider/region, multi-region active-active deployment, integration aggregator, and AI model vendor should be decided from customer, reliability, security, and cost requirements—not novelty.