# Bounded Context Canvas

## Context name
Decision Recording and Audit

## Purpose
Record human decisions with rationale, authority, and evidence references.

## Business owner
FOC Duty Operator

## Decisions owned
- Decision types and required authority
- Deferral policies and expiry

## Inbound information
- Operator input
- Exposure identifiers and evidence references

## Outbound information
- Decision records and audit log

## Aggregates
- DecisionRecord
- Deferral

## Entities and value objects
- AuthorityRole
- DecisionType
- EvidenceReference

## Domain events
- DecisionRecorded
- DeferralExpired

## Invariants and policies
- Append-only audit trail
- Authority role must be named

## Upstream and downstream contexts
- Upstream: Exposure Correlation
- Downstream: Safety Governance, Reporting

## Translation needs
- Map UI actions to audit schema

## Authority boundary
- No write-back to operational systems

## Failure and degraded modes
- Queue decisions when connectivity degraded

## Data classification and retention
- Immutable records with timestamps

## Open questions
- Export format for external audits
