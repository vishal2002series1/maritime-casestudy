# Domain Landscape

## Core subdomains

| Subdomain | Differentiating decision | Key rules | Owner |
|---|---|---|---|
| Fleet exposure prioritization | Which vessels require cross-functional review now | Explainable ranking; safety signals never suppressed | Fleet Operations Director |
| Vessel evidence investigation | Which evidence is controlling and current | Provenance visible; conflicts retained | Marine and Technical Superintendents |
| Decision recording and audit | What decision was made and why | Append-only; authority named | FOC Operator |
| Safety governance | What safety events require escalation | DPA feed immune to commercial filters | DPA |

## Supporting subdomains

| Subdomain | Capability | Dependency |
|---|---|---|
| Identity and provenance | Resolve vessel, voyage, port-call identity without overwriting sources | All evidence views |
| Evidence correlation rules | Detect compound exposures across domains | Fleet prioritization |
| Data quality and freshness | Classify stale, missing, conflicted evidence | All evidence views |
| Decision window estimation | Estimate time-to-action and show assumptions | Fleet prioritization and investigation |
| AI assistance | Summaries and options with advisory-only guardrails | Vessel investigation |

## Generic subdomains

| Subdomain | Reusable capability | Build/buy/reuse decision |
|---|---|---|
| Authentication and authorization | Role-based access control | Reuse standard IAM |
| Audit logging | Immutable decision record storage | Build minimal store |
| Observability | Usage and health monitoring | Reuse tooling |
