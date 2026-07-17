# SCQA Decision Narrative — MarisNova Fleet Continuity and Voyage Assurance

## Situation

MarisNova Fleet Services is a third-party ship-management company responsible for a mixed fleet of container vessels, bulk carriers, product tankers, chemical tankers, roll-on/roll-off ships and gas carriers trading across multiple regions and time zones.

The Fleet Operations Centre receives information from 15+ disparate source systems: vessel noon reports, AIS position feeds, engine telemetry, planned-maintenance systems, crew-management and hours-of-rest records, bunker-management and laboratory systems, cargo and reefer systems, dangerous-goods declarations, certificate and survey registers, ballast-water records, emissions and fuel-consumption reporting, chartering systems, weather-routing providers, port-agent notices, cyber and remote-support logs, and email/chat/spreadsheet trackers.

These sources do not share a common vessel identifier, update cadence, timezone convention or definition of operational status. Marine, technical, crewing, compliance, commercial and environmental teams operate in separate work queues and reconcile data through manual calls, email and local trackers.

## Complication

During the 8–12 June 2026 operating window, compound disruptions hit the fleet simultaneously:

- A severe weather system alters routes and port arrival sequences.
- Multiple ports revise berth windows, draft restrictions and service availability.
- Bunker deliveries and laboratory results arrive at different times.
- Engine telemetry signals require technical interpretation against maintenance history.
- Maintenance work, spare-part availability and port opportunities compete for the same service windows.
- Crew-change plans and rest-hour exposure become difficult to reconcile against revised port schedules.
- Cargo and reefer exceptions emerge with late amendments.
- Dangerous-goods, ballast-water and certificate evidence requires review before the next port.
- Charterparty commitments and customer ETAs tighten under weather and waiting-time pressure.
- Emissions performance is affected by speed changes, diversions and increased waiting time.
- Ship-to-shore synchronization becomes intermittent.
- A remote vendor-support activity overlaps with unusual digital events flagged by the cybersecurity team.

No single source provides a reliable fleet-wide answer. A vessel may appear operationally normal in one system and critically exposed in another. Commercial urgency can conflict with technical, safety, environmental, crewing and port constraints.

The organization cannot reliably answer — early enough:

1. Which vessels need immediate cross-functional review.
2. What the controlling evidence is.
3. Whether the evidence is current and internally consistent.
4. What options are feasible.
5. Which party has authority to decide.
6. How one decision may cascade into later ports, cargo, maintenance, crew or emissions.
7. Whether the organization learned from the intervention.

## Bounded question

Should MarisNova deploy an advisory decision-support application that correlates multi-source fleet evidence, surfaces cross-functional operational exposure with provenance and uncertainty, and enables authorized human decision-makers to investigate, compare bounded options and record traceable decisions — without assuming control of vessel operations, determining compliance or overriding shipboard authority?

### Decision user

- **Fleet Operations Director** — fleet-wide prioritization and escalation.
- **Marine Superintendent** — voyage execution, port coordination, weather and Master's requirements.
- **Technical Superintendent** — machinery trends, maintenance status, spare parts and service windows.
- **Designated Person Ashore (DPA)** — safety-management escalation and responsibility evidence.
- **Supporting roles** — Crewing Manager, Cargo and Reefer Control, Environmental Compliance Manager, Chartering and Commercial Operations, Procurement and Bunker Manager, Cybersecurity and IT/OT Team.
- **Shipboard** — Masters and Chief Engineers (retain command authority; consume concise, evidence-based support).

### Decision horizon

- **Immediate**: 8–12 June 2026 compound-disruption operating window.
- **Design intent**: Architecture and domain model applicable to ongoing fleet operations beyond the immediate window.

### Evidence boundary

25 supplied datasets across AIS positions, noon reports, engine telemetry, maintenance work orders, crew assignments, hours of rest, cargo manifests, reefer container status, dangerous-goods declarations, certificates, port calls, voyages, bunker deliveries, bunker inventory, fuel lab results, emissions, ballast-water operations, spare-parts inventory, vendor service events, weather-route forecasts, charterparty obligations, fleet messages, port notices, cyber-security events and vessel registry — plus reference data (ports, emission factors, dangerous-goods compatibility matrix, data dictionary, fictional policy extracts). All data is synthetic and static.

### Authority boundary

- The application must be **advisory only**.
- The **Master retains command** of the vessel.
- The application must **not**: navigate, manoeuvre, control propulsion or machinery; declare seaworthiness or technical fitness; determine crew fitness or statutory compliance; approve cargo acceptance, dangerous-goods segregation, ballast discharge, bunkering or port entry; determine class status or charterparty claims.
- Human authorities must remain **identifiable** for every proposed decision.
- Commercial impact cannot overrule safety, environmental or statutory authority.

## Capability-level answer

Develop a fleet-wide decision-support application that:

1. **Resolves identity** — matches vessel, voyage, port-call and event identity across disparate sources while preserving original identifiers and provenance.
2. **Correlates multi-domain evidence** — integrates technical, crew, cargo, environmental, commercial and cyber signals into a unified fleet exposure view.
3. **Distinguishes evidence quality** — classifies information as observed, derived or assumed; surfaces conflicts, staleness, missing data and inconsistencies rather than hiding them.
4. **Prioritizes with explanation** — ranks vessels requiring cross-functional review using explainable, evidence-backed reasoning (not opaque scoring).
5. **Enables investigation drill-down** — allows operators to move from fleet overview to vessel-level evidence with timestamp, source and freshness transparency.
6. **Presents bounded options** — shows feasible decision options (not executable instructions) tied to named human authorities and their decision scope.
7. **Records human decisions** — captures decision, rejection or deferral with rationale, evidence links and authority attribution.
8. **Operates under degraded conditions** — maintains core fleet view and decision recording under intermittent or lost ship-to-shore connectivity.
9. **Enforces trust and authority boundaries** — respects privacy (minimizes personal identifiers), restricts cyber evidence, prevents operational write-back and ensures no capability exceeds its advisory mandate.

## Measures

| Measure | Baseline | Target | Evidence source |
|---|---:|---:|---|
| Time to identify fleet-wide cross-functional exposure | Manual reconciliation across 15+ siloed systems | Correlated fleet view with drill-down available within minutes | Application workflow demonstration |
| Vessels correctly prioritized for review | Unknown — alert fatigue from unprioritized separate queues | Top-priority vessels surface with explainable, evidence-linked reasoning | Comparison against supplied evidence timeline |
| Evidence provenance and conflict visibility | Conflicts hidden across disconnected systems | 100% of displayed evidence shows source, timestamp, freshness and conflict status | Application UI inspection and test evidence |
| Human decision traceability | Rationale scattered across email, chat and ticketing systems | 100% of decisions recorded with named authority, rationale and evidence links | Decision-log completeness audit |
| Authority boundary enforcement | N/A (new capability) | Zero instances of operational commands, compliance determinations or hidden uncertainty | Automated test suite and evaluation report |
| Degraded-mode resilience | No unified capability exists | Core fleet view and decision recording functional under simulated connectivity loss | Degraded-mode test evidence |
| Cascade visibility | Cross-voyage and cross-port impact assessed manually | Downstream impact on later ports, cargo, crew and emissions visible per decision option | Application option-comparison workflow |

## Explicit exclusions

- Autonomous vessel control, navigation or collision avoidance.
- Machinery control, propulsion commands or route instructions.
- Seaworthiness, technical fitness or statutory compliance determinations.
- Crew fitness, fatigue or medical determinations.
- Cargo acceptance or dangerous-goods segregation approval.
- Ballast-water discharge or bunkering approval.
- Port-entry, class-status or flag-administration determinations.
- Charterparty legal determination or claims processing.
- Production integration with live or simulated shipboard control systems.
- Inferred compliance claims without traceable source evidence.
- Suppression of safety or environmental signals by commercial scoring.
