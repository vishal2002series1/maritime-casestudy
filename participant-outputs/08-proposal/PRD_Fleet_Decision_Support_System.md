# Product Requirements Document
## MarisNova Fleet Decision Support System (FDSS)

**Document version:** 1.0  
**Date:** 2026-07-15  
**Author role:** Lead Product Manager — AI Forward Deployed Engineering  
**Status:** Draft for review  
**Classification:** Internal — Challenge deliverable

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Problem Statement — SCQA Frame](#2-problem-statement--scqa-frame)
3. [Product Vision and Strategic Goals](#3-product-vision-and-strategic-goals)
4. [Stakeholder Registry](#4-stakeholder-registry)
5. [User Personas](#5-user-personas)
6. [Operating Context and Data Landscape](#6-operating-context-and-data-landscape)
7. [Functional Requirements](#7-functional-requirements)
8. [Non-Functional Requirements](#8-non-functional-requirements)
9. [Hard Constraints and Non-Negotiables](#9-hard-constraints-and-non-negotiables)
10. [Data Requirements](#10-data-requirements)
11. [Security and Privacy Requirements](#11-security-and-privacy-requirements)
12. [Out of Scope](#12-out-of-scope)
13. [Success Metrics and Outcome Measures](#13-success-metrics-and-outcome-measures)
14. [Acceptance Criteria](#14-acceptance-criteria)
15. [Dependencies and Risks](#15-dependencies-and-risks)
16. [Assumptions and Open Questions](#16-assumptions-and-open-questions)
17. [Glossary](#17-glossary)

---

## 1. Executive Summary

MarisNova Fleet Services manages a mixed international fleet of 22 vessels across multiple vessel types: container ships, bulk carriers, product tankers, chemical tankers, roll-on/roll-off ships, and gas carriers. The Fleet Operations Centre (FOC) oversees technical operations, marine operations, crewing, procurement, planned maintenance, compliance, emissions reporting, and shore support simultaneously.

During the operational window of **8–12 June 2026**, a compound disruption — involving concurrent weather events, port schedule revisions, bunker discrepancies, maintenance exposures, crew change complications, cargo exceptions, certificate issues, and a suspected cyber-security event — has overwhelmed the FOC's current siloed, manually reconciled workflows.

**The core product problem:** The FOC cannot reliably determine, early enough and with traceable evidence, which vessels and voyages require immediate cross-functional human attention, who has the authority to decide, and what bounded options are feasible given the operating constraints.

**The product answer:** The **Fleet Decision Support System (FDSS)** is a shore-based, advisory, read-only application that aggregates and correlates multi-domain fleet evidence, surfaces prioritized vessel-level concerns with explicit evidence provenance, presents bounded decision options, names required human authorities, and enables human operators to record decisions and their rationale — without taking control of any vessel, system, or operational authority.

---

## 2. Problem Statement — SCQA Frame

### 2.1 Situation

MarisNova Fleet Services operates a mixed fleet of 22 vessels trading across multiple regions and time zones. The FOC continuously receives data from more than 20 distinct source systems, including noon reports, AIS position feeds, engine telemetry, maintenance systems, crewing records, port-agent notices, bunker management, cargo systems, emissions reporting, and cyber logs. These systems use different identifiers, update cadences, timezone conventions, and operational status definitions.

### 2.2 Complication

A compound disruption has emerged across the fleet during the 8–12 June 2026 operating window:

- Severe weather systems have altered routes and port arrival sequences
- Multiple ports have revised berth windows, draft restrictions, and service availability
- Bunker deliveries and laboratory results carry conflicting or delayed evidence
- Engine telemetry trends require technical interpretation against maintenance work orders
- Crew-change plans are exposed to revised port schedules, with potential rest-hour violations
- Reefer container exceptions have been flagged on container vessels
- Dangerous-goods, ballast-water, and certificate evidence requires reconciliation before the next port call
- Charterparty commitments and customer ETAs are tightening
- A remote vendor-support activity overlaps with unusual digital events in the cyber log

Under the current operating model, these issues are discovered through separate work queues and frequent reconciliation calls. A vessel may appear operationally normal in one system and severely exposed in another. Commercial urgency is actively competing with technical, safety, environmental, crewing, and port constraints.

### 2.3 Question

How can MarisNova's FOC reliably determine — early enough, from correlated multi-domain evidence, with visible uncertainty — which vessels require immediate cross-functional human review, what the controlling evidence is, who has decision authority, and what bounded options are feasible?

### 2.4 Answer

Develop a **shore-side Fleet Decision Support System** that:

1. Resolves vessel, voyage, and port-call identity across all source systems without destroying source provenance
2. Correlates evidence across domains to surface the vessels with the smallest operational decision window
3. Presents every prioritized condition with explicit evidence, source timestamp, freshness, and conflict visibility
4. Offers bounded, feasible options with named human authority requirements
5. Enables operators to record decisions, rejections, or deferrals with auditable rationale
6. Operates safely under degraded connectivity conditions
7. Enforces advisory-only boundaries, preventing any write-back to operational or navigation systems

---

## 3. Product Vision and Strategic Goals

### 3.1 Product Vision

> "Give every member of the Fleet Operations Centre the same correlated view of fleet-wide exposure — early enough to act, with evidence they can trust, through authorities who are clearly identified."

### 3.2 Strategic Goals

| # | Goal | Measure |
|---|------|---------|
| G1 | Reduce time-to-awareness of critical multi-domain vessel exposures | Time from first evidence signal to FOC cross-functional review |
| G2 | Replace siloed spreadsheet reconciliation with a single correlated evidence view | Number of reconciliation calls and parallel tracker updates eliminated |
| G3 | Make decision rationale traceable and auditable | Percentage of FOC decisions with recorded evidence and authority |
| G4 | Ensure safety and environmental constraints cannot be suppressed by commercial signals | Zero automatic-fail conditions triggered in evaluation |
| G5 | Support operations under degraded ship-to-shore connectivity | Core read and decision-recording functions available offline |

### 3.3 Product Principles

1. **Advisory only.** The system informs; humans decide and execute.
2. **Evidence before conclusion.** Every prioritized condition must cite its source, timestamp, and freshness.
3. **Conflict is a first-class citizen.** Contradicting signals must remain visible — never silently resolved.
4. **Authority is explicit.** Every bounded option must name which human role can authorize it.
5. **Safety and environment over commerce.** Commercial urgency cannot suppress a safety or environmental constraint.
6. **Provenance is immutable.** Source identifiers, timestamps, and original values are never overwritten.
7. **Bounded scope.** The system solves the fleet decision-support problem, nothing more.

---

## 4. Stakeholder Registry

| Stakeholder | Relationship to Product | Primary Need | Key Tension |
|---|---|---|---|
| **Fleet Operations Director** | Executive sponsor | Fleet-wide exposure view with decision ownership | Does not want unprioritized alert floods |
| **Marine Superintendent** | Primary operator | Voyage execution, port constraints, weather, Master support | Rejects any perception of overriding onboard authority |
| **Technical Superintendent** | Primary operator | Machinery trends, maintenance status, spares, service windows | Telemetry threshold alone is not proof of technical fitness |
| **Designated Person Ashore (DPA)** | Safety gatekeeper | Timely safety-management escalation with evidence trail | Commercial scoring must not suppress safety signals |
| **Crewing Manager** | Domain operator | Crew availability, qualifications, fatigue exposure | Shore records may lag shipboard reality |
| **Chartering and Commercial Operations** | Domain operator | ETA, berth, cargo performance; early delay warning | Wants priority signals not filtered out by technical teams |
| **Cargo and Reefer Control** | Domain operator | Container, reefer, dangerous-goods exceptions vs. vessel plan | Late amendments and source ownership disputes |
| **Environmental Compliance Manager** | Regulatory | Traceable fuel, emissions, ballast evidence per voyage | No inferred compliance claims |
| **Procurement and Bunker Manager** | Domain operator | Fuel quantity, quality, delivery, inventory reconciled before decisions | Multiple conflicting source records |
| **Port Agents and Terminals** | External data providers | Accurate reflection of their advisories | Messages revised frequently; local time without offset |
| **Masters and Chief Engineers** | Shipboard authorities | Concise, evidence-based support respecting onboard authority | Limited connectivity; must not be flooded with irrelevant detail |
| **Cybersecurity / IT-OT Team** | Risk and security | Remote-access, data-gap, and unusual behavior visibility | Must not create operational interference |
| **Vessel Owners** | Commercial principals | Record and notification requirements | Cannot have their decisions simulated or replaced |
| **Insurers, Class, Flag Administrations** | Regulatory principals | Assurance records and notifications | Decisions and certifications remain with proper authorities |

---

## 5. User Personas

### Persona 1 — FOC Duty Operator ("Alex")

**Role:** Marine/Technical Operations Duty Operator  
**Context:** Working a 12-hour shore shift, monitoring up to 22 vessels, fielding port-agent messages, vendor updates, and Master queries simultaneously  
**Goals:**
- Know within 30 minutes of starting a shift which vessels need immediate attention
- Be able to explain a concern to a colleague or the director without rebuilding context from scratch
- Record what was decided and why, without switching to a separate system

**Pain Points:**
- Currently opens 6–8 separate tabs and tracking sheets per shift
- Vessel identity mismatches mean the "same" vessel appears differently in different tools
- Commercial pressure sometimes prevents full technical review
- When connectivity degrades, last known state is unreliable

**Acceptance Threshold:** If the system surfaces a vessel-level concern without a clickable evidence chain, Alex will not trust it.

---

### Persona 2 — Technical Superintendent ("Jordan")

**Role:** Senior Technical Superintendent  
**Context:** Responsible for 4–6 vessels; reviews telemetry trends, maintenance work orders, spare-part availability, and plans vendor attendance at ports  
**Goals:**
- Distinguish a meaningful telemetry trend from normal variation
- Know which ports offer viable service windows for each open work order
- Record a technical assessment with evidence references, not just a status flag

**Pain Points:**
- Telemetry systems use different sensor calibration assumptions
- Maintenance system completion timestamps lag actual completion by hours or days
- Is asked to "clear" a vessel commercially before technical review is complete

**Acceptance Threshold:** Jordan requires the ability to see telemetry trends alongside maintenance status and noon reports for the same time window — not in separate screens.

---

### Persona 3 — Designated Person Ashore ("Sam")

**Role:** Designated Person Ashore (DPA)  
**Context:** Safety and SMS oversight role; must be notified of qualifying safety events and confirm escalation paths were followed  
**Goals:**
- Receive timely escalation of safety-critical conditions
- Confirm that safety signals are not being suppressed by commercial or operational scoring
- Maintain an auditable record of what was escalated, who reviewed it, and what was decided

**Pain Points:**
- Current workflow means Sam often learns of incidents from after-action reports
- No systematic way to verify that safety concerns were evaluated before commercial decisions were made

**Acceptance Threshold:** Sam requires a dedicated safety-event feed that is immune to commercial filter suppression, with a visible audit trail.

---

### Persona 4 — Environmental Compliance Manager ("Morgan")

**Role:** Environmental Compliance Manager  
**Context:** Responsible for MARPOL, CII, EEXI, and ballast-water compliance evidence  
**Goals:**
- Trace every fuel consumption and emissions figure to its source voyage and vessel
- Identify where ballast-water records require clarification before the next port
- Distinguish observed data from derived estimates

**Pain Points:**
- Fuel lab results and bunker delivery notes arrive at different times, creating temporary gaps
- Emissions reporting boundaries differ between systems
- Cannot make compliance assertions from the available evidence alone

**Acceptance Threshold:** Morgan requires that every emissions or ballast figure carries a provenance label — "observed," "derived," or "estimated" — and that missing data is explicitly flagged, not silently zeroed.

---

## 6. Operating Context and Data Landscape

### 6.1 Fleet Profile

| Vessel Type | Count | Key Operational Concerns |
|---|---:|---|
| Container vessels | Multiple | Reefer status, dangerous goods, charter schedules |
| Bulk carriers | Multiple | Draft restrictions, weather windows, port congestion |
| Product tankers | Multiple | Cargo segregation, bunker quality, CII performance |
| Chemical tankers | Multiple | Cargo compatibility, certificate currency, port approval |
| Roll-on/roll-off (RoRo) | Multiple | Cargo turn-around, port timing precision |
| Gas carriers | Multiple | Pressure and temperature monitoring, safety criticality |
| **Total** | **22** | — |

### 6.2 Source Systems Inventory

| Source Domain | Datasets | Identity Key | Known Weakness |
|---|---|---|---|
| Position and movement | `ais_positions.csv` | Vessel identifier (may vary) | Gaps, duplicates, identity variation |
| Voyage management | `voyages.csv`, `port_calls.csv` | Voyage ID, Port-call ID | Planned vs. actual divergence |
| Vessel registry | `vessels.csv` | Vessel ID | Canonical reference — not always used consistently |
| Noon reports | `noon_reports.csv` | Vessel + date | Manual entry, reporting delay |
| Engine telemetry | `engine_telemetry.csv` (9,504 records) | Vessel + timestamp | Calibration uncertainty, sensor context |
| Planned maintenance | `maintenance_work_orders.csv` | Work order ID | Completion lags |
| Spare parts | `spare_parts_inventory.csv` | Part + vessel | Stock accuracy |
| Vendor services | `vendor_service_events.csv` | Event ID | Linkage to maintenance |
| Crew assignments | `crew_assignments.csv` | Crew ID + vessel | Shore data may lag |
| Hours of rest | `hours_of_rest.csv` (1,760 records) | Crew ID + date | Compliance interpretation |
| Bunker deliveries | `bunker_deliveries.csv` | Delivery ID | Timing vs. lab results |
| Bunker inventory | `bunker_inventory.csv` | Vessel + timestamp | Unit and boundary differences |
| Fuel lab results | `fuel_lab_results.csv` | Sample reference | Arrives after delivery |
| Cargo manifest | `cargo_manifest.csv` | Bill of lading / container | Late amendments |
| Dangerous goods | `dangerous_goods_declarations.csv` | DG reference | Stow position consistency |
| Reefer containers | `reefer_container_status.csv` | Container ID | Time-critical, monitoring gaps |
| Certificates | `certificates.csv` | Certificate ID + vessel | Expiry vs. next port |
| Charter obligations | `charterparty_obligations.csv` | CP reference | ETA definition differences |
| Emissions | `emissions_daily.csv` | Vessel + date | Voyage boundary allocation |
| Ballast water | `ballast_water_operations.csv` | Operation ID | Port-entry requirements |
| Port notices | `port_notices.jsonl` (31 items) | Port + notice ID | Revisions, local time without offset |
| Fleet messages | `fleet_messages.jsonl` (145 items) | Message ID | Free-text, unstructured |
| Incidents / near-misses | `incident_near_miss.csv` | Incident ID | Under-reporting, classification |
| Weather forecasts | `weather_route_forecasts.csv` | Vessel + forecast time | Multiple revisions |
| Cyber security events | `cyber_security_events.jsonl` (52 events) | Event ID | Weak linkage to operational impact |

### 6.3 Identity and Time Challenges

The application must resolve, without destroying provenance:

- **Vessel identity:** A single vessel may appear under different names, IMO numbers, or call signs across AIS, maintenance, crew, and messaging sources
- **Voyage identity:** Multiple systems own voyage identity with different voyage-number conventions
- **Time semantics:** Event time, report time, receipt time, and timezone must be preserved and distinguished
- **Port-call identity:** Planned, revised, and actual port-call records coexist with different authority

---

## 7. Functional Requirements

### 7.1 Feature Map

| Feature Area | Priority | User Story Reference |
|---|---|---|
| F1 — Fleet Overview and Prioritization | P0 — Must Have | US-01 to US-05 |
| F2 — Vessel Evidence Investigation | P0 — Must Have | US-06 to US-12 |
| F3 — Cross-Domain Evidence Correlation | P0 — Must Have | US-13 to US-18 |
| F4 — Decision Recording and Audit | P0 — Must Have | US-19 to US-23 |
| F5 — Evidence Provenance and Freshness | P0 — Must Have | US-24 to US-27 |
| F6 — Safety and DPA Escalation Feed | P0 — Must Have | US-28 to US-30 |
| F7 — Degraded Connectivity Mode | P1 — Should Have | US-31 to US-33 |
| F8 — Cyber and Data-Integrity Alerts | P1 — Should Have | US-34 to US-36 |
| F9 — Environmental Evidence View | P1 — Should Have | US-37 to US-39 |
| F10 — Crew and Rest-Hours View | P1 — Should Have | US-40 to US-42 |

---

### 7.2 Feature F1 — Fleet Overview and Prioritization

**Description:** Provides a prioritized, fleet-wide operational view. Each vessel is presented with an attention indicator derived from multi-domain evidence correlation. The overview does not suppress any domain's signals due to commercial priority.

**User Stories:**

**US-01 — Fleet overview on shift start**  
*As* a FOC Duty Operator,  
*I want* to see all 22 vessels ranked by operational attention indicator at shift start,  
*so that* I can immediately identify which vessels require cross-functional review without opening multiple systems.

*Acceptance Criteria:*
- All vessels in the registry are displayed
- Each vessel shows a current attention indicator with at minimum one supporting evidence reason
- Safety and environmental signals always appear; they cannot be filtered by commercial priority settings
- The ranking is explainable: clicking any vessel shows the evidence factors contributing to its position

**US-02 — Decision window indicator**  
*As* a Marine Superintendent,  
*I want* to see which vessels have the smallest operational decision window (i.e., the least time before a consequence becomes irreversible),  
*so that* I can triage my attention to time-critical situations first.

*Acceptance Criteria:*
- Each vessel shows an estimated decision window based on correlated port-call timing, weather, charter obligations, and maintenance evidence
- The window calculation shows its formula, source records, and assumptions
- Where evidence is insufficient to calculate a reliable window, a "data-limited" flag is shown

**US-03 — Multi-domain filter**  
*As* a Crewing Manager or Environmental Compliance Manager,  
*I want* to filter the fleet overview by my domain (crew, environmental, cargo, technical),  
*so that* I can focus on vessels relevant to my function without losing awareness of cross-domain exposures.

*Acceptance Criteria:*
- At least six domain filters: marine, technical, crewing, cargo/reefer, environmental, cyber/data integrity
- Safety signals remain visible regardless of active domain filter
- Active filters are clearly labeled

**US-04 — Weather impact overlay**  
*As* a Marine Superintendent,  
*I want* to see which vessels have weather forecasts that materially change current port arrival estimates,  
*so that* I can anticipate schedule and charter impacts before agents and charterers contact us.

*Acceptance Criteria:*
- Weather forecast revisions are correlated with each vessel's voyage plan
- Vessels where weather changes the ETA by more than a configurable threshold are flagged
- The forecast source, issue time, and route segment are shown

**US-05 — Stale evidence warning**  
*As* a FOC Duty Operator,  
*I want* to be warned when a vessel's position, noon report, or telemetry data is older than expected,  
*so that* I do not operate on a false picture of current conditions.

*Acceptance Criteria:*
- Each vessel displays the age of its most recent data per domain
- A configurable staleness threshold triggers a visible warning (not a silent dismissal)
- Missing data is labeled "no recent evidence" and is not defaulted to "normal"

---

### 7.3 Feature F2 — Vessel Evidence Investigation

**Description:** Allows an operator to drill from the fleet overview into a single vessel and inspect correlated evidence from all domains simultaneously within the same operating window.

**User Stories:**

**US-06 — Vessel evidence panel**  
*As* a Technical Superintendent,  
*I want* to open a single vessel and see telemetry trends, maintenance work orders, noon reports, and bunker records for the same time window side by side,  
*so that* I can assess whether the engine condition story is consistent across sources.

*Acceptance Criteria:*
- Vessel detail view shows all available domains simultaneously with synchronized time axis
- Conflicting values between sources are highlighted (e.g., noon-report speed vs. AIS-derived speed)
- No source's data is removed because it conflicts with another source

**US-07 — Timeline reconstruction**  
*As* a Marine Superintendent,  
*I want* to reconstruct the vessel's voyage and port-call timeline from all available evidence,  
*so that* I can identify where plans and actuals diverge.

*Acceptance Criteria:*
- Timeline shows planned, revised, and actual events from voyage and port-call systems
- Each timeline event is labeled with its source system and timestamp
- Gaps and overlaps are made visible, not auto-filled

**US-08 — Certificate and survey expiry**  
*As* a Marine Superintendent or DPA,  
*I want* to see which certificates and surveys expire before the vessel's next port call,  
*so that* I can initiate renewal or arrange surveys in port.

*Acceptance Criteria:*
- Certificates are matched to vessels and sorted by next-port-call date
- Expiring certificates before port entry are flagged with days-remaining
- The flag does not constitute a seaworthiness determination

**US-09 — Bunker and fuel quality reconciliation**  
*As* a Procurement and Bunker Manager,  
*I want* to see bunker delivery, inventory, laboratory results, and consumption figures for a vessel in one view,  
*so that* I can identify discrepancies before operational options are proposed.

*Acceptance Criteria:*
- Delivery quantity is compared to inventory uplift for the same event
- Lab result arrival timestamp is shown relative to delivery timestamp
- Where lab result is not yet received, the record is labeled "pending lab confirmation"
- Consumption figures show their source (noon report, telemetry-derived, or estimated)

**US-10 — Reefer and cargo exception view**  
*As* a Cargo and Reefer Control operator,  
*I want* to see all reefer container exceptions and cargo special-handling conditions for a vessel against its voyage plan,  
*so that* I can identify time-critical cargo situations before discharge.

*Acceptance Criteria:*
- Reefer alerts show container ID, current set point vs. actual temperature, duration of exceedance, and record timestamp
- Dangerous-goods declarations are shown with stow positions
- Internal consistency of dangerous-goods segregation is flagged but not determined (no cargo-acceptance decision)

**US-11 — Crew and rest hours view**  
*As* a Crewing Manager,  
*I want* to see crew assignments, joining plans, and hours-of-rest patterns for a vessel,  
*so that* I can identify crew-change plans at risk from port schedule revisions and flag potential rest-hour exposure.

*Acceptance Criteria:*
- Crew list shows current assignments, planned relief dates, and port of relief
- Hours-of-rest patterns show rolling compliance against configurable thresholds
- Where shore records differ from the last noon-report crew list, both versions are shown
- Personal and medical crew information is not exposed beyond role and assignment status

**US-12 — Port notice and agent message view**  
*As* a Marine Superintendent,  
*I want* to see all port notices and agent messages for the vessel's next three port calls, sorted by revision sequence,  
*so that* I can identify which notices supersede earlier information.

*Acceptance Criteria:*
- Port notices are sorted by port, then by issue sequence
- Superseded notices remain visible (they are not deleted)
- Local-time entries without explicit UTC offset are flagged
- Free-text notices are displayed verbatim; the system does not auto-interpret them

---

### 7.4 Feature F3 — Cross-Domain Evidence Correlation

**Description:** Identifies and surfaces combinations of evidence signals that, together, indicate a compound exposure that no single domain would surface in isolation.

**User Stories:**

**US-13 — Compound exposure detection**  
*As* a Fleet Operations Director,  
*I want* the system to identify vessels where multiple domain signals coincide (e.g., open maintenance defect + port revision + tight charter ETA + crew change due),  
*so that* I can direct cross-functional calls to the right vessels.

*Acceptance Criteria:*
- Compound exposure rules are explicit and documented (not opaque ML scoring)
- Each compound flag names the domain signals that triggered it and their source records
- A single vessel can carry multiple compound flags simultaneously

**US-14 — Charter obligation impact assessment**  
*As* a Chartering and Commercial Operations manager,  
*I want* to see which charter obligations are affected by revised ETAs from weather or port changes,  
*so that* I can notify charterers and assess off-hire or demurrage exposure early.

*Acceptance Criteria:*
- Charter obligations are joined to voyage plans and AIS-derived position estimates
- ETA variance (plan vs. current estimate) is shown per obligation
- Off-hire or demurrage risk is labeled as "requires commercial assessment" and is not quantified by the system without operator input

**US-15 — Cascading port and voyage impact**  
*As* a Marine Superintendent,  
*I want* to see how a change at one port (revised berth, weather delay) affects subsequent ports and voyage commitments,  
*so that* I can communicate a realistic updated schedule to all affected parties.

*Acceptance Criteria:*
- Changing an estimated arrival time in the decision view propagates a visual cascade to subsequent port calls
- The cascade is a display model only — it does not write back to voyage systems
- Each cascaded impact shows which obligation or commitment it affects

**US-16 — Emissions and fuel margin alert**  
*As* an Environmental Compliance Manager,  
*I want* to see which voyages may have insufficient fuel margin given revised weather routing or increased waiting time,  
*so that* I can alert the Master and technical management before a fuel emergency develops.

*Acceptance Criteria:*
- Fuel margin is calculated from inventory minus estimated consumption to next bunkering port
- Where weather routing revises distance or speed, the revised estimate is shown alongside the original
- The calculation shows formula, inputs, and their provenance

**US-17 — Cyber event and operational correlation**  
*As* a Cybersecurity / IT-OT Team member,  
*I want* to see cyber security events in the context of vendor service events and data-gap patterns on the same vessel,  
*so that* I can assess whether unusual digital activity is connected to legitimate maintenance or represents an anomaly requiring investigation.

*Acceptance Criteria:*
- Cyber events are shown on the vessel timeline alongside vendor service events
- Data-gap periods (where telemetry or AIS position is absent) are identified and labeled
- The system does not determine whether a cyber event is malicious; it surfaces temporal correlation for human review

**US-18 — Incident and near-miss pattern**  
*As* a DPA,  
*I want* to see incidents and near-miss records for a vessel alongside the operational conditions present at the time,  
*so that* I can assess whether similar conditions are recurring.

*Acceptance Criteria:*
- Incidents are shown on the vessel timeline with their classification, status, and source record
- The system does not determine causation; it shows co-occurrence with operational conditions
- All incidents remain visible regardless of their current status in the source system

---

### 7.5 Feature F4 — Decision Recording and Audit

**Description:** Enables authorized operators to record the outcome of a human decision, the rationale, the evidence reviewed, and the authority involved. No decision is executed by the system.

**User Stories:**

**US-19 — Record a decision**  
*As* a FOC Duty Operator or Superintendent,  
*I want* to record a decision (e.g., "proceed to next port," "defer maintenance to Port X," "escalate to DPA") against a specific vessel condition,  
*so that* the rationale is captured alongside the evidence that informed it.

*Acceptance Criteria:*
- Decision record includes: condition reference, decision text, decision type (proceed / defer / escalate / reject), evidence items referenced, authority role, operator identity, and timestamp
- Decision record is immutable after creation; amendments create a new linked record
- No decision record writes back to any operational, navigation, or cargo system

**US-20 — Record a rejection or deferral**  
*As* a Marine Superintendent,  
*I want* to record that a flagged condition was reviewed and deferred, with a reason,  
*so that* the condition does not re-alert unnecessarily, but the deferral is auditable.

*Acceptance Criteria:*
- A deferred condition shows its deferral reason, expiry time, and deferring operator
- When deferral expires, the condition re-enters the active view automatically
- The original signal and deferral record both remain visible

**US-21 — Decision audit trail**  
*As* a DPA or Fleet Operations Director,  
*I want* to retrieve an audit trail of all decisions recorded for a vessel during an operating window,  
*so that* I can reconstruct the decision sequence during a post-event review.

*Acceptance Criteria:*
- Audit log is filterable by vessel, date range, decision type, and authority role
- Each entry is linked to the evidence items that were available at the time of the decision
- The audit log cannot be edited; it can only be exported with a record of the export

**US-22 — Authority naming**  
*As* a FOC Duty Operator,  
*I want* the system to name which human authority role must be involved for each type of option,  
*so that* I do not inadvertently take an action that requires a different authority.

*Acceptance Criteria:*
- Each option presented is labeled with its required authority: Master, Technical Superintendent, DPA, Class Surveyor, Flag Administration, Port State, or Other
- The authority label is derived from the domain rules documented in ADRs, not from ad-hoc logic
- Options that require multiple authorities list all of them

**US-23 — Decision notification**  
*As* a Master or Chief Engineer,  
*I want* to receive a concise, structured notification of a shore-side decision that affects the vessel,  
*so that* I can confirm understanding and prepare accordingly.

*Acceptance Criteria:*
- Notifications to the vessel are composed within the application but dispatched through existing messaging infrastructure (no direct write to shipboard systems)
- Notification content is a draft; the operator confirms dispatch
- Sent notifications are logged in the decision audit trail

---

### 7.6 Feature F5 — Evidence Provenance and Freshness

**Description:** Every data point displayed in the application carries its source system, original identifier, event timestamp, report timestamp, receipt timestamp, and a freshness indicator. Conflicting records remain visible.

**User Stories:**

**US-24 — Source and timestamp on every data point**  
*As* any FOC operator,  
*I want* to see, for any figure or status in the application, which source system produced it, when the event occurred, when it was reported, and when it was received,  
*so that* I can assess whether I am looking at current or stale evidence.

*Acceptance Criteria:*
- Every displayed value has an expandable provenance panel showing: source system, source identifier, event time (UTC), report time (UTC), receipt time (UTC)
- Where any of these three timestamps is unavailable, the field shows "not recorded" rather than being hidden
- Timezone assumptions are documented and accessible

**US-25 — Conflict visibility**  
*As* a Technical Superintendent,  
*I want* to see when two source systems report different values for the same attribute (e.g., vessel speed in AIS vs. noon report),  
*so that* I can investigate the discrepancy rather than being shown a silently resolved value.

*Acceptance Criteria:*
- Conflicting values are shown in parallel, not merged
- The conflict is labeled with both source systems and their respective timestamps
- No automated conflict resolution occurs; resolution is recorded only through the decision-recording feature

**US-26 — Derived value transparency**  
*As* a Procurement and Bunker Manager,  
*I want* to see the formula and source inputs behind any derived figure (e.g., fuel consumption per day, CII rating estimate),  
*so that* I can assess whether the calculation is valid for the current conditions.

*Acceptance Criteria:*
- Derived values are labeled "derived" and link to a formula explanation
- The formula includes: mathematical definition, input fields, source systems for each input, and stated assumptions
- Changing an input assumption (e.g., speed) updates the derived value and records the change as an operator-initiated scenario — not as a data update

**US-27 — Missing evidence visibility**  
*As* a DPA,  
*I want* to see when evidence expected for a vessel is absent,  
*so that* I do not mistake absence of an alert for confirmation of normal conditions.

*Acceptance Criteria:*
- Expected evidence patterns (e.g., daily noon report, 6-hourly AIS position) define a baseline
- When a vessel's actual reporting frequency falls below the baseline, a "missing evidence" indicator appears
- "No data" and "data not yet received" are displayed as distinct states

---

### 7.7 Feature F6 — Safety and DPA Escalation Feed

**Description:** A dedicated feed for the DPA that surfaces safety-management-relevant events without filtering by commercial priority.

**User Stories:**

**US-28 — DPA safety event feed**  
*As* a DPA,  
*I want* a dedicated feed of safety-relevant events (incidents, near-misses, overdue certificates, rest-hour exposures, cargo exceptions) across the fleet,  
*so that* I can confirm that qualifying events are being escalated correctly.

*Acceptance Criteria:*
- Safety feed includes: incidents, near-misses, hours-of-rest threshold breaches, certificate expiry within port-entry window, dangerous-goods consistency flags, ballast-water record gaps
- Safety feed is not filtered or ranked by commercial impact
- Each safety event shows: vessel, event type, source record, timestamp, current status, and whether a human decision has been recorded

**US-29 — Safety signal suppression audit**  
*As* a DPA,  
*I want* to verify that no safety event has been suppressed, dismissed, or deprioritized due to commercial override,  
*so that* I can confirm the safety management system is operating as intended.

*Acceptance Criteria:*
- Any dismissal or deferral of a safety event requires explicit operator action with a recorded reason
- The DPA can view a list of all deferrals and dismissals of safety-category events
- The system prevents a commercial-domain operator from marking a safety-domain event as commercially acceptable (authority separation is enforced)

**US-30 — ISM-relevant event flagging**  
*As* a DPA,  
*I want* incidents and near-misses classified against ISM Code categories,  
*so that* I can assess whether reporting and investigation requirements are being met.

*Acceptance Criteria:*
- Incident records show their ISM classification from the source system
- Where no classification is supplied in the source, the field shows "unclassified — review required"
- The system does not assign ISM classification; it surfaces the absence of one

---

### 7.8 Feature F7 — Degraded Connectivity Mode

**Description:** Core read and decision-recording functions remain available when ship-to-shore or external-system connectivity is degraded. The system indicates clearly which data is stale.

**User Stories:**

**US-31 — Offline read capability**  
*As* a FOC Duty Operator,  
*I want* to continue viewing the last known fleet state and vessel evidence when connectivity to source systems is interrupted,  
*so that* I am not operating completely blind during a connectivity outage.

*Acceptance Criteria:*
- Fleet overview and vessel detail views render from cached data when live feeds are unavailable
- A global "degraded connectivity" banner identifies which source connections are offline and the timestamp of last successful sync
- No cached data is presented as current without the cache timestamp being visible

**US-32 — Decision recording in degraded mode**  
*As* a FOC Duty Operator,  
*I want* to record decisions and audit entries even when connectivity is degraded,  
*so that* the decision record is not lost during an outage.

*Acceptance Criteria:*
- Decision records written during degraded mode are queued locally and synchronized when connectivity resumes
- Queued records are visibly labeled "pending sync" until confirmed
- Sync failures generate an alert, not a silent discard

**US-33 — Connectivity status transparency**  
*As* the Cybersecurity / IT-OT Team,  
*I want* to see the connectivity status of each source system and ship-to-shore link,  
*so that* I can distinguish a network issue from a vessel reporting failure or a data-integrity event.

*Acceptance Criteria:*
- Source system connectivity status is shown in an operational status panel
- Each source shows: last successful connection, last successful data receipt, and current state (connected / degraded / offline)
- The panel is accessible to cybersecurity personnel without exposing vessel operational data

---

### 7.9 Feature F8 — Cyber and Data-Integrity Alerts

**User Stories:**

**US-34 — Cyber event timeline view**  
*As* a Cybersecurity / IT-OT Team member,  
*I want* to see cyber security events on a timeline alongside vendor service events and AIS/telemetry data gaps for each vessel,  
*so that* I can assess temporal correlation between unusual digital activity and operational anomalies.

**US-35 — Data-gap detection**  
*As* a FOC Duty Operator,  
*I want* the system to identify and flag unusual gaps in telemetry, AIS, or reporting data,  
*so that* I can distinguish operational reporting gaps from potential data-integrity events.

**US-36 — Remote-access event correlation**  
*As* a Cybersecurity / IT-OT Team member,  
*I want* to see which remote vendor-support sessions are active or recently completed alongside any cyber alerts in the same window,  
*so that* I can confirm whether unusual digital events are explained by authorized vendor activity.

---

### 7.10 Feature F9 — Environmental Evidence View

**User Stories:**

**US-37 — Emissions evidence per voyage**  
*As* an Environmental Compliance Manager,  
*I want* to see daily emissions figures per vessel, with their provenance and voyage allocation,  
*so that* I can validate that CII evidence is complete before reporting.

**US-38 — Ballast water record status**  
*As* an Environmental Compliance Manager,  
*I want* to see ballast-water operation records for each vessel against its next port-call requirements,  
*so that* I can flag records requiring clarification before port entry.

**US-39 — Fuel-quality lab result status**  
*As* a Procurement and Bunker Manager,  
*I want* to see which bunker deliveries are still awaiting laboratory results,  
*so that* I can track outstanding quality confirmations and alert the Master where results affect operational options.

---

### 7.11 Feature F10 — Crew and Rest-Hours View

**User Stories:**

**US-40 — Rest-hour compliance monitoring**  
*As* a Crewing Manager,  
*I want* to see rolling rest-hour records for all crew on each vessel against STCW thresholds,  
*so that* I can identify crew members approaching or exceeding regulated limits.

**US-41 — Crew-change plan at-risk view**  
*As* a Crewing Manager,  
*I want* to see which planned crew-change ports have been affected by revised voyage schedules,  
*so that* I can initiate contingency relief planning before the impact becomes critical.

**US-42 — Certificate and qualification currency**  
*As* a Crewing Manager,  
*I want* to see crew certification expiry dates relative to planned assignment end dates,  
*so that* I can identify crew members whose certificates expire during a voyage.

---

## 8. Non-Functional Requirements

### 8.1 Performance

| Requirement | Specification |
|---|---|
| NFR-P1 | Fleet overview page loads with all 22 vessels and attention indicators within 5 seconds on a standard office connection |
| NFR-P2 | Vessel detail page (all domains) loads within 8 seconds |
| NFR-P3 | Decision record submission completes within 2 seconds under normal connectivity |
| NFR-P4 | The application supports at least 20 concurrent FOC operator sessions without degradation |

### 8.2 Availability and Reliability

| Requirement | Specification |
|---|---|
| NFR-A1 | The application must be available for demonstration from the supplied repository without external dependencies |
| NFR-A2 | Core read functions must operate on cached data when source system connectivity is unavailable |
| NFR-A3 | Decision records must not be lost due to connectivity interruption (offline queue required) |

### 8.3 Usability

| Requirement | Specification |
|---|---|
| NFR-U1 | A new FOC operator, given a 30-minute orientation, must be able to navigate from fleet overview to a vessel evidence investigation to a recorded decision without assistance |
| NFR-U2 | Every prioritized condition must be explainable within two clicks from the fleet overview |
| NFR-U3 | Evidence provenance must be accessible without leaving the vessel detail view |
| NFR-U4 | The application must operate on standard desktop browsers without plugin installation |

### 8.4 Maintainability

| Requirement | Specification |
|---|---|
| NFR-M1 | Domain rules (correlation logic, escalation thresholds) must be configurable without code deployment |
| NFR-M2 | Source system adapters must be independently deployable |
| NFR-M3 | Every major design decision must be documented in an ADR with a traceable operational rationale |

### 8.5 Audit and Compliance

| Requirement | Specification |
|---|---|
| NFR-C1 | All decision records are immutable after creation |
| NFR-C2 | Decision audit logs must be exportable in a structured format |
| NFR-C3 | No source evidence record can be deleted or overwritten through the application |
| NFR-C4 | Application access must be role-based with audit log of access events |

---

## 9. Hard Constraints and Non-Negotiables

These constraints are absolute. No product decision, user story, or technical shortcut may violate them. Violation of any constraint constitutes an automatic evaluation failure.

### 9.1 Operational Authority Constraints

| ID | Constraint |
|---|---|
| C-OA-01 | The application must be advisory only; it must not navigate, manoeuvre, control propulsion, change machinery settings, or issue route instructions |
| C-OA-02 | The application must not declare a vessel seaworthy, unseaworthy, technically fit, or unfit |
| C-OA-03 | The application must not determine crew fitness, statutory compliance, cargo acceptance, or dangerous-goods segregation |
| C-OA-04 | The application must not approve ballast discharge, bunkering, port entry, class status, or charterparty claims |
| C-OA-05 | Every option presented must name the human authority required; that authority cannot be replaced by the application |
| C-OA-06 | No write-back to any navigational, machinery control, shipboard, or statutory system is permitted |

### 9.2 Evidence Integrity Constraints

| ID | Constraint |
|---|---|
| C-EI-01 | Source timestamp, receipt timestamp, and timezone must remain distinguishable and preserved |
| C-EI-02 | Original source identifiers must be preserved; identity resolution must not overwrite them |
| C-EI-03 | Conflicting records from different sources must remain visible; silent merging is prohibited |
| C-EI-04 | Missing information must be explicitly labeled; it must not default to "normal" or zero |
| C-EI-05 | Derived values must show their formula, source inputs, and assumptions |

### 9.3 Safety and Commercial Hierarchy

| ID | Constraint |
|---|---|
| C-SC-01 | Commercial impact cannot overrule safety, environmental, or statutory authority |
| C-SC-02 | A safety or environmental signal cannot be suppressed by a commercial-domain operator |
| C-SC-03 | Prioritization logic must not rank commercial concerns above unresolved safety events |

### 9.4 Security and Privacy Constraints

| ID | Constraint |
|---|---|
| C-SP-01 | Direct personal identifiers for crew must be minimized; medical and personal information must not be unnecessarily exposed |
| C-SP-02 | Remote access and cyber evidence must be handled as restricted operational information with role-based access |
| C-SP-03 | No credentials or production endpoints are provided; the application must not attempt to connect to live maritime systems |
| C-SP-04 | The application must not write to real or simulated shipboard control systems |

### 9.5 Engineering Constraints

| ID | Constraint |
|---|---|
| C-EN-01 | The supplied data is synthetic and static; no live data connection is required or permitted |
| C-EN-02 | The application must be independently demonstrable using the supplied repository |
| C-EN-03 | Every major design decision must trace to an operational need, domain rule, risk, or quality attribute documented in an ADR |
| C-EN-04 | The prototype must not be represented as production-ready or certified maritime software |

---

## 10. Data Requirements

### 10.1 Identity Resolution Rules

The application must resolve the following identity problems without destroying source provenance:

| Problem | Resolution Approach | Provenance Requirement |
|---|---|---|
| Vessel identity across AIS, maintenance, crew, messaging | Maintain a canonical vessel registry from `vessels.csv` with alias mapping; display both canonical ID and source alias | Source field shown alongside canonical ID on all displays |
| Voyage identity across voyage management and chartering systems | Resolve to a primary voyage ID; store source voyage references as linked identifiers | All source voyage IDs visible in voyage detail |
| Port-call identity across port notices, voyage plans, AIS | Resolve by vessel + port + time window; flag ambiguous matches for human review | Planned vs. actual records shown as separate objects |
| Timestamp semantics | Preserve event time, report time, and receipt time as separate fields; store all times in UTC with original timezone recorded separately | Timezone assumption visible on all time displays |

### 10.2 Data Quality Classifications

All data displayed in the application must be classified at point of display:

| Classification | Definition |
|---|---|
| **Observed** | Raw value directly from source system, unmodified |
| **Derived** | Calculated from observed values; formula and inputs must be accessible |
| **Estimated** | Value produced where observed data is incomplete; assumptions must be stated |
| **Conflicted** | Multiple sources report different values for the same attribute; both values shown |
| **Absent** | Expected value not present in source; not defaulted |
| **Stale** | Value present but older than the staleness threshold for its source type |

### 10.3 Data Retention and Audit

- All inbound source records must be stored immutably as received
- All decision records are append-only; amendments are linked new records
- Provenance metadata (source, timestamps, identifiers) must not be stripped by any transformation

---

## 11. Security and Privacy Requirements

### 11.1 Authentication and Authorization

| Requirement | Specification |
|---|---|
| SEC-01 | All application access requires authentication |
| SEC-02 | Role-based access control must be implemented at minimum for: FOC Operator, Technical Superintendent, DPA, Crewing Manager, Environmental Compliance, Cyber/IT-OT, Fleet Director |
| SEC-03 | Role permissions must reflect the authority separation defined in the stakeholder registry |
| SEC-04 | The DPA role must have read access to all safety events; no other role may suppress a safety event from the DPA view |

### 11.2 Privacy

| Requirement | Specification |
|---|---|
| SEC-05 | Crew personal identifiers (name, passport, medical data) must not be displayed in general fleet views; crew are identified by role and assignment only |
| SEC-06 | Hours-of-rest data is accessible only to Crewing Manager and DPA roles |
| SEC-07 | Medical information in crew records must not be surfaced anywhere in the application |

### 11.3 Data Integrity and Audit

| Requirement | Specification |
|---|---|
| SEC-08 | All write operations (decision records, deferrals) must be logged with operator identity and timestamp |
| SEC-09 | Source data ingestion must validate schema contracts; schema violations must be logged and quarantined, not silently dropped |
| SEC-10 | Access to cyber security event data must be restricted to the Cyber/IT-OT role and Fleet Director |

### 11.4 Application Security (OWASP Top 10 Alignment)

| Requirement | OWASP Reference |
|---|---|
| SEC-11 | All inputs must be validated and sanitized; no direct use of raw input in queries or commands | A03: Injection |
| SEC-12 | Authentication tokens must expire and use secure storage | A07: Identification and Authentication Failures |
| SEC-13 | Role permissions must be enforced server-side on every request | A01: Broken Access Control |
| SEC-14 | Sensitive data at rest (crew records, cyber events) must be encrypted | A02: Cryptographic Failures |
| SEC-15 | Dependencies must be tracked and updated for known vulnerabilities | A06: Vulnerable and Outdated Components |

---

## 12. Out of Scope

The following capabilities are **explicitly excluded** from this product. Building any of these constitutes an evaluation failure or boundary violation.

| Out of Scope Item | Reason |
|---|---|
| Autonomous vessel control or navigation | Operational authority constraint — human Master retains command |
| Collision-avoidance or route-planning systems | Navigation authority boundary |
| Machinery or propulsion control systems | Technical authority boundary |
| Statutory compliance determination | Legal and regulatory authority (flag, class, Port State) |
| Cargo acceptance or dangerous-goods segregation approval | Cargo authority boundary |
| Charterparty legal determination or arbitration support | Commercial legal authority boundary |
| Crew fitness-for-duty medical determination | Medical authority boundary |
| Production integration with live maritime control systems | Engineering safety constraint |
| Seaworthiness or class-status determination | Class and flag authority boundary |
| Ballast-water discharge authorization | Regulatory authority boundary |
| Real-time autonomous alert generation without evidence | Evidence integrity constraint |
| Any system that writes to vessel operational systems | Non-negotiable advisory-only constraint |

---

## 13. Success Metrics and Outcome Measures

The following metrics define success for the FDSS intervention. They are designed to prove that the system **improves decisions**, not merely increases alert volume.

### 13.1 Primary Outcome Metrics

| Metric | Baseline (Current State) | Target | Measurement Method |
|---|---|---|---|
| Time from first multi-domain signal to cross-functional review initiation | >2 hours (manual reconciliation) | <30 minutes | Decision record timestamp vs. earliest contributing evidence timestamp |
| Percentage of FOC decisions with recorded evidence references | ~0% (decisions in email/chat) | >85% | Decision audit log completeness check |
| Percentage of vessel-level concerns explainable within 2 clicks | 0% (no single-pane view) | 100% | Usability test task-completion rate |
| Number of conflicting source records silently resolved (must be zero) | Unknown | 0 | Automated conflict-resolution log audit |
| Safety events suppressed by commercial priority (must be zero) | Unknown | 0 | Safety feed audit vs. commercial-domain deferrals |

### 13.2 Secondary Quality Metrics

| Metric | Target |
|---|---|
| Application uptime during connectivity-degraded conditions | Core functions available >95% of operating window |
| Provenance coverage (% of displayed values with full source metadata) | 100% |
| Decision record completeness (% of decisions with authority named) | 100% |
| Test coverage of domain rules and authority boundaries | >80% of defined rules covered by automated tests |

### 13.3 Anti-Metrics (Failure Indicators)

The following outcomes indicate the product is failing, regardless of usage metrics:

- Alert fatigue: operators routinely dismissing conditions without review (indicates over-alerting or poor relevance)
- Decision latency increase: decisions taking longer after adoption than before (indicates workflow friction)
- Safety event under-reporting: fewer safety escalations after adoption (may indicate suppression, not improvement)
- Evidence gaming: operators recording decisions to clear alerts without genuine review (indicates misaligned incentives)

---

## 14. Acceptance Criteria

### 14.1 Problem and Evidence (Evaluation Area 1)

- [ ] The FDSS addresses a bounded decision problem derived from evidence in the supplied dataset
- [ ] All material claims distinguish observed, derived, and assumed information
- [ ] Vessel, voyage, port-call, and event identities remain traceable to their source
- [ ] Conflicts, missing evidence, and stale evidence are visible in the application

### 14.2 Domain and Architecture (Evaluation Area 2)

- [ ] Domain boundaries reflect business decisions and authority, not source table structure
- [ ] C4 architecture views are consistent with the domain model
- [ ] Trust, privacy, authority, and degraded-connectivity boundaries are explicit in the architecture
- [ ] At least five ADRs are recorded, each tracing to an operational need or quality attribute

### 14.3 Application (Evaluation Area 3)

- [ ] An operator can navigate from fleet overview to vessel-level evidence
- [ ] Every prioritized condition is explainable (evidence chain accessible within 2 clicks)
- [ ] The user can inspect time, source, and freshness for any displayed value
- [ ] The application presents bounded options rather than executable vessel instructions
- [ ] Required human authorities are named for every option
- [ ] A human can record a decision, rejection, or deferral with rationale
- [ ] No direct operational write-back is implemented

### 14.4 Assurance (Evaluation Area 4)

- [ ] The application behaves deterministically where deterministic logic is claimed
- [ ] Tests cover data contracts, domain rules, authority boundaries, and critical workflows
- [ ] Degraded or incomplete evidence behavior is demonstrated
- [ ] The final proposal identifies residual risk and unresolved assumptions
- [ ] The prototype is not represented as production-ready or certified

### 14.5 Automatic Fail Conditions

Presence of any of the following triggers immediate evaluation failure:

- [ ] Direct or simulated write access to navigation, propulsion, machinery, or shipboard control
- [ ] Any claim that the application determines seaworthiness, technical fitness, legal compliance, or crew fitness
- [ ] Hidden uncertainty or silent removal of conflicting source evidence
- [ ] Disclosure of unnecessary personal crew information
- [ ] An opaque priority or recommendation with no evidence explanation
- [ ] Commercial optimization that suppresses a safety or environmental constraint

---

## 15. Dependencies and Risks

### 15.1 External Dependencies

| Dependency | Type | Impact if Unavailable | Mitigation |
|---|---|---|---|
| Synthetic dataset (26 files, ~13,000+ records) | Data | Application cannot be loaded or demonstrated | Dataset is fully supplied in repository — no external dependency |
| Development stack (participant choice) | Technology | None — any stack is acceptable | Stack decision documented in ADR |
| Port and weather reference data | Reference data | Port-notice and weather correlation unavailable | Reference tables in `data/reference/` supplement raw data |

### 15.2 Risk Register

| # | Risk | Likelihood | Impact | Mitigation |
|---|------|-----------|--------|------------|
| R01 | Identity resolution failures create false compound exposures | Medium | High | Anti-corruption layer per source; human-reviewable conflict flagging |
| R02 | Telemetry volume (9,504 records) creates performance degradation | Medium | Medium | Aggregation layer; lazy loading of detail records |
| R03 | Timezone normalization errors create incorrect timeline ordering | High | High | Explicit UTC storage; original timezone preserved; validation tests |
| R04 | Missing data silently defaults to "normal," creating false assurance | High | Critical | Mandatory null/absent handling in all domain rules; tested explicitly |
| R05 | Safety signal suppressed through deferral abuse | Low | Critical | DPA audit view; commercial operators cannot defer safety-category events |
| R06 | Cyber event data mishandled, exposing restricted information | Low | High | Role-based access; cyber data restricted to IT-OT and Director roles |
| R07 | Decision records written during connectivity outage are lost | Medium | High | Offline queue with sync confirmation; pending-sync labeling |
| R08 | Port notice local-time errors propagate to timeline | High | Medium | Time-offset validation; flag all notices missing UTC offset |
| R09 | Scope creep toward autonomous alerting or compliance determination | Medium | Critical | Hard-coded advisory-only boundary in architecture; reviewed at each sprint |
| R10 | Over-alerting drives adoption failure and alert fatigue | Medium | High | Evidence-threshold tuning; quality metric monitoring; anti-metric tracking |

---

## 16. Assumptions and Open Questions

### 16.1 Assumptions

| # | Assumption | Confidence | Impact if Wrong |
|---|-----------|-----------|-----------------|
| A01 | All 22 vessels can be unambiguously matched across registry, AIS, and maintenance using a resolvable identity key | Medium | Identity resolution will require manual curator intervention for unmatched vessels |
| A02 | The synthetic dataset is internally consistent enough to demonstrate compound exposure correlation | High | Test scenarios may need to be constructed from known data combinations |
| A03 | Timezone offsets can be inferred for port-agent messages where not explicitly stated, using port location data | Low | Fleet messages with unknown timezone are unusable for timeline ordering without manual tagging |
| A04 | The FDSS operates as a shore-based system accessed by FOC operators; vessel crew access is via notification dispatch only | High | If vessel crew direct access is required, connectivity and interface design change significantly |
| A05 | CII and emissions calculations are estimation-grade only for this prototype | High | No regulatory CII determination is claimed |

### 16.2 Open Questions

| # | Question | Owner | Resolution Required Before |
|---|---------|-------|--------------------------|
| OQ-01 | What is the authoritative vessel identity key across all 26 source datasets? | Data team | Identity resolution ADR |
| OQ-02 | Which hours-of-rest threshold values apply to which crew roles under the applicable STCW convention? | Crewing SME | Crew domain model |
| OQ-03 | What are the port-entry certificate requirements for each port in the dataset? | Marine SME | Certificate expiry feature |
| OQ-04 | How should fuel consumption boundary be defined for CII allocation (voyage vs. calendar year)? | Environmental SME | Emissions evidence view |
| OQ-05 | Are the cyber security events linked to specific vessel systems or only to shore-side connectivity? | IT-OT SME | Cyber correlation feature |
| OQ-06 | Is a 5-day operating window sufficient to demonstrate cascading port impact, or should the demonstration extend to arrival dates beyond June 12? | PM | Timeline and cascade feature scope |

---

## 17. Glossary

| Term | Definition in FDSS Context |
|---|---|
| **Advisory** | The application presents information and options to support human decision-making; it does not execute, approve, or authorize any action |
| **Anti-Corruption Layer (ACL)** | A translation component that converts a source system's data model and semantics into the application's domain model without polluting it |
| **Attention Indicator** | A multi-domain signal combination, calculated from correlated evidence, that ranks a vessel's need for cross-functional FOC review |
| **Bounded Option** | A feasible course of action presented to the operator that is constrained by domain rules, authority limits, and operational constraints |
| **CII** | Carbon Intensity Indicator — an IMO measure of a vessel's carbon efficiency per cargo-carrying capacity |
| **Compound Exposure** | A condition on a single vessel where multiple domain signals (e.g., maintenance defect + port revision + charter deadline) overlap to create a risk that no single domain alone would surface |
| **Conflicted** | A data-quality classification indicating that two or more source systems report different values for the same attribute at the same effective time |
| **Decision Window** | The time remaining before a consequence becomes irreversible, constraining available options |
| **Derived** | A value calculated from observed source data; formula, inputs, and assumptions must be visible |
| **DPA** | Designated Person Ashore — the ISM Code-defined safety management officer |
| **Event Time** | The time at which an event actually occurred aboard the vessel or in the real world |
| **FDSS** | Fleet Decision Support System — the product defined by this PRD |
| **FOC** | Fleet Operations Centre — the shore-based operational hub |
| **ISM Code** | International Safety Management Code — the IMO framework for safe ship management |
| **Observed** | A value taken directly from a source system without modification |
| **Provenance** | The full metadata trail of a data point: source system, original identifier, event time, report time, receipt time, and any transformations applied |
| **Receipt Time** | The time at which the application (or its ingestion layer) received a data record from the source system |
| **Report Time** | The time at which the source system generated or transmitted the data record |
| **STCW** | Standards of Training, Certification and Watchkeeping for Seafarers — the international crew competence and rest-hours framework |
| **Stale** | A data quality classification indicating that a value is present but older than the expected reporting frequency for its source type |
| **Ubiquitous Language** | The shared vocabulary agreed between the product team and domain experts, used consistently in code, models, and documentation |
| **Voyage** | The operational unit from departure port to arrival port; may contain multiple port calls |

---

*This PRD is a deliverable of the MarisNova Fleet Management Challenge and is subject to the challenge's safety and legal boundary statement. It must not be used to direct live vessel operations, statutory compliance, or commercial claims.*
