# Bounded Context Canvas

## Context name
Identity and Provenance

## Purpose
Preserve source identifiers, timestamps, and alias mappings for all evidence.

## Business owner
Data Engineering Lead

## Decisions owned
- Canonical vessel and voyage identity mapping
- Provenance display rules

## Inbound information
- Raw source records (CSV/JSONL)
- Reference data (ports, emission factors)

## Outbound information
- Canonical IDs with source aliases
- Provenance metadata per evidence item

## Aggregates
- Vessel identity
- Voyage identity

## Entities and value objects
- SourceRecord
- Provenance
- Alias

## Domain events
- IdentityMapped
- ProvenanceCaptured

## Invariants and policies
- Never overwrite source identifiers
- Preserve event, report, receipt timestamps

## Upstream and downstream contexts
- Upstream: Source Systems
- Downstream: Exposure Correlation, Decision Support

## Translation needs
- Normalize identifiers and time zones without losing originals

## Authority boundary
- Advisory-only; no write-back

## Failure and degraded modes
- Missing aliases flagged; unresolved identity visible

## Data classification and retention
- Observed and derived labels; immutable source records

## Open questions
- How to handle conflicting vessel aliases at scale
