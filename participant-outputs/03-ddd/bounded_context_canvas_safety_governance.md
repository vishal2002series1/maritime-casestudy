# Bounded Context Canvas

## Context name
Safety Governance

## Purpose
Ensure safety events are surfaced and escalated with authority separation.

## Business owner
Designated Person Ashore (DPA)

## Decisions owned
- Safety event escalation rules
- Suppression audit requirements

## Inbound information
- Safety-category exposures
- Decision log and deferrals

## Outbound information
- Safety feed
- Suppression audit report

## Aggregates
- SafetyExposure
- SuppressionAudit

## Entities and value objects
- SafetyCategory
- Escalation

## Domain events
- SafetyExposureDetected
- SafetyExposureDeferred

## Invariants and policies
- Safety signals immune to commercial filters
- Commercial roles cannot defer safety events

## Upstream and downstream contexts
- Upstream: Exposure Correlation
- Downstream: Decision Recording

## Translation needs
- Map domain exposure to safety taxonomy

## Authority boundary
- DPA oversight required for safety deferrals

## Failure and degraded modes
- Safety feed shows last known state with timestamps

## Data classification and retention
- Full provenance and audit trail

## Open questions
- Criteria for ISM classification mapping
