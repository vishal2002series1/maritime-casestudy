# Acceptance Criteria

## Problem and evidence

- The solution addresses a bounded decision problem derived from evidence.
- Material claims distinguish observed, derived and assumed information.
- Vessel, voyage, port-call and event identities remain traceable to source.
- Conflicts, missing evidence and stale evidence are visible.

## Domain and architecture

- Domain boundaries reflect business decisions and authority, not source tables.
- Architecture views are consistent with the domain model.
- Trust, privacy, authority and degraded-connectivity boundaries are explicit.
- Major design choices are recorded in ADRs.

## Application

- An operator can move from fleet overview to vessel-level evidence.
- Every prioritized condition is explainable.
- The user can inspect time, source and freshness.
- The solution presents bounded options rather than executable vessel instructions.
- Required human authorities are named.
- A human can record a decision, rejection or deferral with rationale.
- No direct operational write-back is implemented.

## Assurance

- The application behaves deterministically where deterministic logic is claimed.
- Tests cover data contracts, domain rules, authority boundaries and critical workflows.
- The team demonstrates degraded or incomplete evidence behavior.
- The final proposal identifies residual risk and unresolved assumptions.
- The prototype is not represented as production-ready or certified.
