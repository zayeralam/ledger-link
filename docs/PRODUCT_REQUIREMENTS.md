# LedgerLink — Product Requirements

## Product summary
LedgerLink is an AI-native financial operations platform for startups and growing businesses. It connects existing financial systems, standardizes financial records, supports evidence-backed reconciliation, and helps finance teams investigate exceptions and complete period-close workflows.

**Positioning:** One financial truth. Every system connected.

LedgerLink is initially an operational layer over existing accounting and payment systems. It is not an accounting ledger replacement, ERP, tax filing product, or autonomous accountant.

## Initial customer
SaaS startups and growing technology businesses with recurring revenue and multiple financial tools. Initial users include founders, finance leads, controllers, accountants, and finance operations staff.

Design for global use, but validate the first commercial workflow with a narrow customer cohort. Global availability does not imply universal country or accounting-standard support.

## Customer problem
Financial records are distributed across accounting platforms, payment processors, banks, billing systems, and spreadsheets. Finance teams spend time importing, normalizing, matching, investigating, and documenting records.

## MVP outcome
A customer can connect supported systems or import supported files, synchronize records, review suggested matches, investigate unmatched items, and export or retain an evidence-backed reconciliation result. The MVP must not silently modify a customer's source ledger.

## MVP scope
### Data ingestion
- Start with CSV import and connector feasibility work for QuickBooks Online, Xero, and Stripe.
- Preserve source system, source account, external record identifier, ingestion timestamp, and sync status.
- Make ingestion idempotent; validate and quarantine invalid input with actionable errors.
- Support incremental synchronization where provider APIs permit it.

### Canonical financial data
Initial concepts: organization, user, integration, external account, legal entity, currency, account, transaction, invoice, payment, reconciliation run, match, exception, and audit event.

Preserve source identifiers and provenance. Retain raw provider payloads only where legally and contractually permitted, with access controls and minimization.

### Reconciliation
- Deterministic exact matching using documented rules.
- Explicit tolerance, date-window, and currency handling.
- Show evidence and rule for every candidate match.
- Keep ambiguous matches unresolved for human review.
- Prevent incompatible reuse of source records.
- Version reconciliation rules and record the version used.

### Financial intelligence
- Answer only from authorized, synchronized data.
- Cite underlying records and calculation methods in the UI.
- Distinguish verified facts, derived calculations, and hypotheses.
- Never invent missing financial information.
- AI may summarize and prioritize exceptions; deterministic services own arithmetic and matching decisions.

### Close workspace
Period checklist, reconciliation status, unresolved exceptions, reviewer comments, approvals, and exportable evidence/activity history.

## Current canonical data foundation

The initial persisted financial schema provides organization-scoped external accounts and normalized financial transactions. Each transaction preserves its source account and external record identifier. Database uniqueness prevents duplicate source records within the same organization/account boundary, and a composite foreign key prevents cross-organization account references.

Amounts use fixed-precision decimal storage and each record carries a three-character uppercase currency code. Currency conversion and cross-currency aggregation are intentionally not implemented.

## MVP non-goals
- Replacing a general ledger or ERP.
- Autonomous journal posting or ledger mutation.
- Tax preparation or filing.
- Payroll processing.
- Investment advice or lending decisions.
- Universal country, accounting-standard, or provider coverage.
- AI-generated financial numbers without reproducible calculations and source evidence.

## Trust and correctness
- Use decimal-safe arithmetic, never binary floating point for money.
- Store currency codes with monetary values; define rounding rules explicitly.
- Preserve source timestamps and normalize timestamps to UTC while retaining relevant source timezone/context.
- Make derived amounts reproducible from versioned inputs and rules.
- Maintain durable audit history for material actions.
- Require explicit authorization for any future write-back integration.
- Do not claim certification without independent validation and formal certification.

## MVP acceptance criteria
1. Re-importing the same source records does not create duplicates.
2. Every imported record traces to its source system and external identifier.
3. Invalid records are rejected or quarantined with actionable reasons.
4. Matching rules are deterministic, tested, and versioned.
5. Ambiguous records are surfaced for review rather than auto-confirmed.
6. Monetary calculations use decimal-safe arithmetic and explicit currency rules.
7. AI explanations link to authorized evidence and do not perform authoritative arithmetic.
8. Organization boundaries are enforced in every data-access path.
9. Material user actions are auditable.
10. Tests cover normal, boundary, duplicate, malformed, and cross-tenant cases.

## Product metrics
Measure match precision on a labeled validation set, manual-review rate, reconciliation completion time, sync failure rate, duplicate-ingestion rate, evidence coverage, active workspaces, pilot activation, retention, and willingness to pay. Do not publish accuracy claims without a documented dataset, denominator, and evaluation method.

## Open decisions
Validate which provider integration creates the strongest initial value, which workflow is most painful and frequent, what data may be retained, acceptable matching tolerances, required reports/exports, and applicable country-specific obligations.