# MarisNova Solution Proposal

## 1. Executive decision request
Approve the FDSS prototype as the bounded, advisory-only solution for fleet decision support and authorize a production integration plan.

## 2. Evidence-backed problem statement
The Fleet Operations Centre cannot reliably determine which vessels require immediate cross-functional review because evidence is fragmented, inconsistent, and time-asynchronous across 20+ sources. FDSS correlates evidence, preserves provenance, and makes conflicts and staleness visible without operational write-back.

## 3. Target operating workflow
1. Fleet overview ranks vessels by explainable attention score and decision window.
2. Operators drill into vessel evidence with provenance and conflict visibility.
3. Bounded options are reviewed with named authority roles.
4. Human decisions are recorded with rationale and audit trail.

## 4. Measurable outcomes
- Time-to-awareness for top exposures reduced to minutes.
- 100% of decisions recorded with authority and evidence links.
- Zero suppression of safety signals by commercial filters.

## 5. Domain ownership
Core subdomains: exposure prioritization, vessel investigation, decision audit, safety governance. Supporting: identity/provenance, data quality, decision window estimation.

## 6. Target architecture
Streamlit UI + backend services + correlation engine over static evidence stores, with append-only decision log and optional AI assistance for summaries only.

## 7. Key decisions and trade-offs
- Preserve all conflicting source evidence; do not auto-resolve.
- Advisory-only posture; no operational commands or approvals.
- Degraded mode uses cached evidence with staleness indicators.

## 8. Safety, environmental, security, and governance controls
- Safety feed immune to commercial suppression.
- Cyber and crew data restricted by role.
- Explicit authority labeling for all decisions.

## 9. Data and integration strategy
Read-only ingestion from synthetic CSV/JSONL. Production plan requires adapter services with immutable storage and provenance fields preserved.

## 10. Human adoption and operating model
Aligns to FOC shift workflow: fast triage, evidence drill-down, and decision capture with minimal tool switching.

## 11. Phased roadmap
Phase 1: Prototype validation and rule refinement.
Phase 2: Ingestion adapters and audit hardening.
Phase 3: Production integration and governance rollout.

## 12. Delivery assumptions
Existing IAM and observability tooling available. Source system owners provide contract definitions and access agreements.

## 13. Residual risks
- Identity resolution complexity across all sources.
- Over-reliance on derived metrics without operator review.
- Organizational change and adoption lag.

## 14. Sponsor decisions required
- Confirm scope boundaries and advisory-only constraints.
- Approve data access agreements and integration funding.
- Endorse safety governance and authority separation rules.

## Prototype vs production
The current application is a prototype using static synthetic data and is not production-ready or certified for maritime operations.
