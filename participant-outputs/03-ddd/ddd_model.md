# Domain Model Summary

## Aggregates

- Vessel
- Voyage
- PortCall
- Exposure
- DecisionRecord

## Entities and value objects

- EvidenceItem
- Provenance
- AuthorityRole
- DecisionWindow
- SafetyCategory

## Domain events

- ExposureDetected
- ExposureResolved
- DecisionRecorded
- DeferralExpired
- SafetyExposureDeferred

## Invariants and policies

- Safety signals are never suppressed by commercial filters.
- Source identifiers and timestamps are preserved without overwrite.
- Decision records are append-only and immutable.
- No operational write-back is permitted.

## Boundary risks and unresolved questions

- How to scale identity resolution for aliases across all sources.
- How to formalize decision window assumptions per vessel class.
- How to map safety categories to ISM classifications consistently.
