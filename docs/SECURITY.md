# LedgerLink — Security Baseline

## Status
This document defines required controls for development and future production readiness. It does not claim that the repository or product currently implements these controls, and it is not a certification or compliance attestation.

## Implemented in the current backend
- Passwords are hashed using Argon2id via pwdlib; plaintext passwords are not persisted.
- Login issues cryptographically random opaque bearer tokens.
- Only SHA-256 digests of session tokens are stored.
- Sessions have a 12-hour expiry and can be revoked through logout.
- Organization membership is checked server-side for the membership endpoint.
- Database constraints enforce unique organization slugs, case-insensitive unique user emails, unique organization memberships, and allowed membership roles.
- Authentication tests cover registration, login, logout, invalid credentials, token-digest storage, and cross-tenant membership denial.

These controls are a starting point, not a complete production authentication or authorization program.

## Security objectives
Protect customer financial data, prevent cross-tenant access, secure third-party integrations, preserve audit integrity, and constrain automated/AI-assisted actions.

## Identity and access
- Use a maintained authentication implementation.
- Require MFA for privileged roles and support secure account recovery.
- Enforce organization membership and role-based authorization server-side.
- Apply least privilege to users, service identities, workers, and integrations.
- Rotate and revoke sessions and integration credentials.
- Never rely on frontend visibility controls as authorization.
- Add login and registration rate limits, email verification, password reset, invitation workflows, and expired-session cleanup before production.
- Define and test a complete role-permission matrix before adding tenant financial-data endpoints.

## Secrets and integration credentials
- Never commit API keys, OAuth secrets, access tokens, refresh tokens, or production credentials.
- Use a managed secret store in deployed environments.
- Encrypt stored integration credentials with managed key material and documented rotation.
- Restrict token access to connector components that require it.
- Redact secrets from logs, traces, error reports, and support exports.
- Validate OAuth state and redirect URIs; use provider-supported least-privilege scopes.

## Data protection
- Enforce TLS for data in transit.
- Encrypt databases, backups, and object storage at rest.
- Define data classification, retention, deletion, and export policies.
- Minimize retained provider payloads and sensitive fields.
- Scope all reads, writes, exports, background jobs, and caches by tenant.
- Establish backup restoration and disaster recovery procedures before production.

## Application security
- Validate external input at trust boundaries.
- Use parameterized database access.
- Apply CSRF protections where cookie-based authentication is used.
- Configure secure cookies, CSP, CORS allowlists, and security headers.
- Rate-limit authentication, integration, and expensive reporting endpoints.
- Verify webhook signatures and reject invalid payloads.
- Pin dependencies and scan for known vulnerabilities.
- Avoid exposing stack traces or sensitive internal details to clients.

## Financial integrity
- Use decimal-safe monetary arithmetic and explicit currency handling.
- Make ingestion and retry paths idempotent.
- Preserve source provenance and reconciliation rule versions.
- Maintain append-only audit events for material financial operations.
- Require explicit human approval for any future source-ledger write-back.
- Separate proposed, reviewed, approved, and executed states.
- Never let an LLM directly mutate financial records or execute arbitrary database operations.

## AI-specific security
- Treat imported records, invoices, descriptions, and documents as untrusted data.
- Defend retrieval and prompting flows against prompt injection.
- Enforce authorization before retrieval, not only in the prompt.
- Minimize sensitive context sent to model providers.
- Validate structured model output and reject unsupported claims.
- Keep tools allowlisted and narrowly scoped.
- Record evidence references and model metadata for AI-generated explanations.
- Provide a deterministic non-AI path for critical calculations and reconciliation.

## Audit and monitoring
Record actor, tenant, action, target, timestamp, outcome, and correlation ID for material actions. Avoid placing secrets or unnecessary sensitive payloads in audit records.

Monitor authentication anomalies, permission failures, connector errors, webhook verification failures, unusual export activity, and repeated reconciliation changes.

## Secure development lifecycle
Before production:
1. Threat-model authentication, tenant boundaries, integrations, ingestion, exports, and AI retrieval.
2. Add automated tests for authorization and tenant isolation.
3. Run dependency and secret scanning in CI.
4. Review database migrations and destructive operations.
5. Perform an independent security assessment.
6. Document incident response, vulnerability handling, backup recovery, and customer notification procedures.
7. Verify applicable privacy, contractual, and regulatory obligations for each launch region.

## Vulnerability reporting
Establish a monitored private reporting channel before inviting external security reports. Until then, do not solicit sensitive vulnerability details in public issues.

## Compliance statements
Do not claim SOC 2, ISO 27001, PCI DSS, GDPR compliance, or any other certification/attestation solely based on this document. Applicability and compliance require scoped legal/security review, operational evidence, and where relevant independent audit or assessment.
