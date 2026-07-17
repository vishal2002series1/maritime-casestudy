# Bounded Context Canvas

## Context name
Exposure Correlation

## Purpose
Detect compound exposures across domains and compute attention ranking.

## Business owner
Fleet Operations Director

## Decisions owned
- Exposure rules and thresholds
- Attention score weighting

## Inbound information
- Evidence items with provenance
- Domain rules and constraints

## Outbound information
- Exposure list per vessel
- Attention score and reasons

## Aggregates
- Exposure
- ExposureSet

## Entities and value objects
- Rule
- EvidenceSummary
- DecisionWindow

## Domain events
- ExposureDetected
- ExposureResolved

## Invariants and policies
- Safety signals never suppressed
- Conflicts remain visible

## Upstream and downstream contexts
- Upstream: Identity and Provenance
- Downstream: Decision Support UI

## Translation needs
- Domain-specific evidence normalization

## Authority boundary
- Advisory-only; no operational recommendations

## Failure and degraded modes
- Use cached evidence with staleness flags

## Data classification and retention
- Derived values show formula and inputs

## Open questions
- How to tune thresholds per vessel class
