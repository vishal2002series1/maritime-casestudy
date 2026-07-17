# Evidence Register

## 1) Repository and source-system map

- Data sources: CSV and JSONL under `data/` representing AIS, voyages, port calls, noon reports, telemetry, maintenance, crew, bunker, cargo, certificates, emissions, ballast, cyber, messages, port notices, weather, and registry.
- Application: Streamlit UI under `fdss-app/ui/` with cached data loading from `backend/data_store.py`.
- Evidence correlation: rules and exposure computation in `backend/correlation/engine_df.py`.
- Decision audit: record and retrieve decisions in `backend/services/fleet_service_df.py`.

## 2) Entities, identifiers, and timestamp semantics

- Vessel identity: canonical registry in `vessels.csv`; aliases appear in AIS, telemetry, maintenance, and messages.
- Voyage identity: `voyages.csv` and `port_calls.csv` use voyage_id and port_call_id; may not align to AIS.
- Time fields: event time, report time, and receipt/ingest time appear across sources; some records include local time without UTC offset (port notices).

## 3) Evidence ownership and authority

- Marine/technical decisions: Marine and Technical Superintendents.
- Safety escalation: DPA role with independent safety feed.
- Crewing and cyber evidence: restricted to specific roles.
- Authority separation: safety and environmental signals cannot be suppressed by commercial priorities.

## 4) Material inconsistencies, gaps, conflicts

- Conflicts between bunker delivered quantity and vessel-received quantity.
- Delayed or missing lab results after bunker delivery.
- Port notices without explicit UTC offsets.
- Telemetry latency between event time and receipt time.

## 5) Stakeholder decisions and horizons

- Fleet Operations Director: immediate cross-functional review within the 8–12 June 2026 window.
- Superintendents: vessel-level operational decisions within hours to days.
- DPA: safety escalation decisions with near-real-time expectations.

## 6) Fact, derivation, assumption, question register

| ID | Type | Statement | Evidence | Status |
|---|---|---|---|---|
| F-01 | Fact | 22 vessels are in the registry | `vessels.csv` | Accepted |
| F-02 | Fact | Port notices may be missing UTC offsets | `port_notices.jsonl` | Accepted |
| D-01 | Derived | Attention score is calculated from exposures | `backend/correlation/engine_df.py` | Accepted |
| A-01 | Assumption | Safety signals remain visible under any filter | Case constraints | Accepted |
| Q-01 | Question | How to resolve conflicting vessel aliases at scale | Open | Open |

## 7) Ten most important investigation hypotheses

1. Multi-domain conflicts create the highest exposure vessels, not single-domain alerts.
2. Stale evidence correlates with higher operational risk due to degraded connectivity.
3. Safety events must remain visible regardless of commercial urgency.
4. Telemetry anomalies need maintenance context to avoid false positives.
5. Bunker discrepancies correlate with lab result delays and inventory variance.
6. Port notice revisions drive cascading schedule impacts.
7. Cyber events are explainable by vendor access windows in some cases.
8. Crew rest-hour risks cluster around revised port schedules.
9. Emissions evidence varies by source and must be labeled derived vs observed.
10. Decision windows are shortest where port and charter constraints overlap.
