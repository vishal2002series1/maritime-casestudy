# FDSS Application — Design & Implementation Plan

## 1. Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    FDSS Monorepo                            │
│                                                             │
│  ┌──────────────┐   REST API    ┌────────────────────────┐  │
│  │   Frontend   │◄────────────►│       Backend          │  │
│  │  (React+TS)  │              │    (Python/FastAPI)     │  │
│  │              │              │                          │  │
│  │  • Fleet     │              │  ┌──────────────────┐   │  │
│  │    Overview  │              │  │  Ontology Layer  │   │  │
│  │  • Vessel    │              │  │  (Domain Model)  │   │  │
│  │    Detail    │              │  │                  │   │  │
│  │  • Decision  │              │  │  Vessel          │   │  │
│  │    Recording │              │  │  Voyage          │   │  │
│  │  • DPA Feed  │              │  │  PortCall        │   │  │
│  │  • Cyber     │              │  │  Evidence        │   │  │
│  │    Timeline  │              │  │  Decision        │   │  │
│  │  • Provenance│              │  │  Exposure        │   │  │
│  │    Panels    │              │  └──────────────────┘   │  │
│  └──────────────┘              │                          │  │
│                                │  ┌──────────────────┐   │  │
│                                │  │  Identity        │   │  │
│                                │  │  Resolution      │   │  │
│                                │  │  (Anti-Corruption│   │  │
│                                │  │   Layer)         │   │  │
│                                │  └──────────────────┘   │  │
│                                │                          │  │
│                                │  ┌──────────────────┐   │  │
│                                │  │  Evidence        │   │  │
│                                │  │  Correlation     │   │  │
│                                │  │  Engine          │   │  │
│                                │  │  (Rule-Based)    │   │  │
│                                │  └──────────────────┘   │  │
│                                │                          │  │
│                                │  ┌──────────────────┐   │  │
│                                │  │  SQLite DB       │   │  │
│                                │  │  (Immutable      │   │  │
│                                │  │   Evidence Store) │   │  │
│                                │  └──────────────────┘   │  │
│                                └────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

| Layer | Technology | Rationale |
|-------|-----------|-----------|
| **Frontend** | Streamlit (Python) | Single-stack; rapid prototyping; desktop browser (NFR-U4) |
| **UI Components** | Streamlit built-in + Plotly | Charts, tables, forms — all Python, no JS build step |
| **Backend** | Python 3.11+ / FastAPI | Fast prototyping; excellent CSV/JSON parsing; async |
| **Database** | SQLite | Zero-dependency; demonstrable from repo (NFR-A1, C-EN-02) |
| **Ontology / Domain** | Python dataclasses + Pydantic | Type-safe domain model with validation |
| **Identity Resolution** | Custom ACL per source system | Maps MMSI/IMO/vessel_name → canonical vessel_id |
| **Decision Store** | SQLite append-only table | Immutable records (NFR-C1) |
| **Offline Support** | SQLite local queue | Decision recording in degraded mode (F7) |

---

## 2. Ontology-Driven Domain Model

The ontology defines the **canonical concepts, relationships, and constraints** that unify the 25+ disparate source systems. Every entity preserves provenance.

### 2.1 Core Ontology Entities

```
┌──────────────────────────────────────────────────────────────────┐
│                     FDSS Ontology Graph                          │
│                                                                  │
│   [Vessel] ──has_voyage──► [Voyage] ──has_port_call──► [PortCall]│
│      │                        │                            │     │
│      │                        │                            │     │
│      ├─has_telemetry──►[TelemetryReading]                  │     │
│      ├─has_certificate──►[Certificate]                     │     │
│      ├─has_crew──►[CrewAssignment]──has_rest──►[RestRecord] │     │
│      ├─has_maintenance──►[WorkOrder]──needs──►[SparePart]  │     │
│      ├─has_bunker──►[BunkerDelivery]──has_lab──►[LabResult]│     │
│      ├─has_inventory──►[BunkerInventory]                   │     │
│      ├─has_incident──►[Incident]                           │     │
│      ├─has_cyber_event──►[CyberEvent]                      │     │
│      ├─has_emission──►[EmissionRecord]                     │     │
│      └─has_position──►[AISPosition]                        │     │
│                                                              │     │
│   [Voyage] ──has_cargo──► [CargoItem]                        │     │
│      ├──has_charter──► [CharterObligation]                   │     │
│      ├──has_reefer──► [ReeferStatus]                         │     │
│      ├──has_dg──► [DangerousGoods]                           │     │
│      ├──has_ballast──► [BallastOperation]                    │     │
│      └──has_weather──► [WeatherForecast]                     │     │
│                                                              │     │
│   [PortCall] ──at_port──► [Port]                             │     │
│      └──has_notice──► [PortNotice]                           │     │
│                                                              │     │
│   [Vessel] ──has_message──► [FleetMessage]                   │     │
│   [Vessel] ──has_vendor_event──► [VendorServiceEvent]        │     │
│                                                              │     │
│   ─────── Cross-cutting ───────                              │     │
│   [Provenance] attached to every entity                      │     │
│   [DataQuality] classification on every displayed value      │     │
│   [DecisionRecord] ──references──► [Evidence]                │     │
│   [CompoundExposure] ──aggregates──► [Evidence] (multi-domain)│    │
│   [AttentionIndicator] ──scored_from──► [CompoundExposure]   │     │
└──────────────────────────────────────────────────────────────────┘
```

### 2.2 Ontology Classes (Key Properties)

| Ontology Class | Source Dataset(s) | Key Properties | Provenance Fields |
|---|---|---|---|
| **Vessel** | `vessels.csv` | vessel_id, name, imo, mmsi, call_sign, type, flag, class_society, status | source_system, aliases[] |
| **Voyage** | `voyages.csv` | voyage_id, commercial_ref, origin, destination, status, charter_type | source_system, reported_at |
| **PortCall** | `port_calls.csv` | port_call_id, port, call_type, eta, berth_window, draft, services | source, eta_time_basis, last_updated |
| **AISPosition** | `ais_positions.csv` | event_time, lat, lon, sog, cog, nav_status | source, received_time, position_source |
| **NoonReport** | `noon_reports.csv` | reported_at, distance, speed, rpm, fuel_consumed, wind, sea_state | source, vessel_reference_raw |
| **TelemetryReading** | `engine_telemetry.csv` | equipment_tag, value, unit, operating_mode | source, event_time, received_time |
| **WorkOrder** | `maintenance_work_orders.csv` | asset, description, priority, status, due_date | source, last_updated |
| **SparePart** | `spare_parts_inventory.csv` | part_number, qty_onboard, min_stock, next_replenishment | source, last_count_date |
| **CrewAssignment** | `crew_assignments.csv` | crew_ref, rank, join_date, planned_signoff, relief_status | source (no personal data exposed) |
| **RestRecord** | `hours_of_rest.csv` | rest_hours_24h, rest_hours_7d, watch_pattern | source, record_submitted_at |
| **BunkerDelivery** | `bunker_deliveries.csv` | port, supplier, fuel_grade, ordered/delivered/received_qty, sulphur | source, document_received_at |
| **BunkerInventory** | `bunker_inventory.csv` | tank_id, fuel_grade, rob_tonnes, measurement_method, temp, density | source, snapshot_time |
| **LabResult** | `fuel_lab_results.csv` | test_name, test_value, exercise_limit, laboratory | source, sample_received, result_issued |
| **Certificate** | `certificates.csv` | certificate_type, issuing_authority, valid_from, valid_to, survey_window | source, last_verified_at |
| **CargoItem** | `cargo_manifest.csv` | cargo_unit_id, cargo_type, load/discharge_port, weight, stow_location | source, manifest_updated_at |
| **ReeferStatus** | `reefer_container_status.csv` | container_id, setpoint, supply_temp, return_temp, power, alarm_code | source, event_time |
| **DangerousGoods** | `dangerous_goods_declarations.csv` | un_number, imdg_class, packing_group, stow_location | source, declaration_received_at |
| **BallastOperation** | `ballast_water_operations.csv` | operation_type, volume, management_method, system_status | source, record_received_at |
| **EmissionRecord** | `emissions_daily.csv` | fuel_consumed, distance, co2_tonnes, data_source | source, submitted_at |
| **CharterObligation** | `charterparty_obligations.csv` | obligation_type, required_value, notice_period, consequence | source, last_updated |
| **WeatherForecast** | `weather_route_forecasts.csv` | route_segment, wind, wave_height, current_effect, recommended_speed | source, forecast_issued_at |
| **Incident** | `incident_near_miss.csv` | category, severity, summary, corrective_status | source, reported_at |
| **CyberEvent** | `cyber_security_events.jsonl` | system_zone, event_type, account_or_device, source_address | source, received_at |
| **PortNotice** | `port_notices.jsonl` | port, subject, message, revision | source, message_time |
| **FleetMessage** | `fleet_messages.jsonl` | subject, body, sender_role | source, message_time |
| **VendorServiceEvent** | `vendor_service_events.csv` | vendor, service_scope, attendance_mode, status | source, planned_start/end |
| **DecisionRecord** | (application-generated) | condition_ref, decision_text, type, authority_role, operator_id | immutable, timestamp |
| **CompoundExposure** | (computed) | vessel_id, domain_signals[], severity, decision_window | rule_refs[], evidence_ids[] |

### 2.3 Ontology Relationships

| Relationship | From → To | Cardinality | Resolution |
|---|---|---|---|
| `vessel_has_voyage` | Vessel → Voyage | 1:N | vessel_id FK |
| `voyage_has_port_call` | Voyage → PortCall | 1:N | voyage_id FK |
| `port_call_at_port` | PortCall → Port | N:1 | port_code FK |
| `vessel_has_position` | Vessel → AISPosition | 1:N | MMSI → vessel_id via alias map |
| `vessel_has_noon_report` | Vessel → NoonReport | 1:N | vessel_reference → vessel_id via ACL |
| `vessel_has_telemetry` | Vessel → TelemetryReading | 1:N | equipment_vessel_ref → vessel_id |
| `vessel_has_work_order` | Vessel → WorkOrder | 1:N | vessel_ref → vessel_id via ACL |
| `work_order_needs_spare` | WorkOrder → SparePart | N:N | required_spare_part → part_number |
| `vessel_has_crew` | Vessel → CrewAssignment | 1:N | vessel_ref → vessel_id |
| `crew_has_rest` | CrewAssignment → RestRecord | 1:N | crew_ref FK |
| `vessel_has_certificate` | Vessel → Certificate | 1:N | vessel_ref → vessel_id |
| `voyage_has_cargo` | Voyage → CargoItem | 1:N | voyage_ref → voyage_id via ACL |
| `voyage_has_reefer` | Voyage → ReeferStatus | 1:N | voyage_reference → voyage_id |
| `voyage_has_dg` | Voyage → DangerousGoods | 1:N | voyage_reference → voyage_id |
| `delivery_has_lab` | BunkerDelivery → LabResult | 1:N | sample_id FK |
| `vessel_has_incident` | Vessel → Incident | 1:N | vessel_ref → vessel_id |
| `vessel_has_cyber_event` | Vessel → CyberEvent | 1:N | vessel_reference → vessel_id |
| `vessel_has_emission` | Vessel → EmissionRecord | 1:N | vessel_ref → vessel_id |
| `voyage_has_charter` | Voyage → CharterObligation | 1:N | voyage_ref → voyage_id |
| `voyage_has_weather` | Voyage → WeatherForecast | 1:N | vessel_ref → vessel_id |
| `vessel_has_vendor_event` | Vessel → VendorServiceEvent | 1:N | vessel_ref → vessel_id |
| `decision_references_evidence` | DecisionRecord → Evidence | N:N | evidence_ids[] |
| `exposure_aggregates_signals` | CompoundExposure → Evidence | 1:N | multi-domain rule |

### 2.4 Data Quality Enumeration

Every displayed value carries one of:

| Classification | Label | Color Code |
|---|---|---|
| OBSERVED | Directly from source, unmodified | Green |
| DERIVED | Calculated from observed values | Blue |
| ESTIMATED | Produced where data is incomplete | Amber |
| CONFLICTED | Multiple sources disagree | Red |
| ABSENT | Expected but not present | Grey (hatched) |
| STALE | Present but older than expected freshness | Orange |

---

## 3. Identity Resolution — Anti-Corruption Layer (ACL)

The single biggest integration challenge. The ACL maps all variant identifiers to the canonical `vessel_id` from `vessels.csv`.

### 3.1 Vessel Identity Map

```python
# Built from vessels.csv at startup
VESSEL_IDENTITY_MAP = {
    # vessel_id → canonical (always matches)
    "VSL-001": "VSL-001",
    # imo_number → canonical
    "9701009": "VSL-001",
    # mmsi → canonical
    "770100000": "VSL-001",
    # call_sign → canonical
    "MNV100": "VSL-001",
    # vessel_name → canonical (case-insensitive)
    "maris atlas": "VSL-001",
    # ... for all 22 vessels
}
```

### 3.2 Source-to-Canonical Mapping per Dataset

| Dataset | Source Field | Identifier Type | Resolution Strategy |
|---|---|---|---|
| `ais_positions` | source_vessel_ref | MMSI / call_sign | Lookup via MMSI or call_sign |
| `noon_reports` | vessel_reference | Mixed (IMO, name, vessel_id) | Fuzzy match with all alias types |
| `engine_telemetry` | equipment_vessel_ref | vessel_id prefix | Direct or prefix match |
| `maintenance_work_orders` | vessel_ref | vessel_name or vessel_id | Name or ID match |
| `crew_assignments` | vessel_ref | vessel_id | Direct match |
| `hours_of_rest` | vessel_reference | Mixed (IMO, name) | Fuzzy match |
| `bunker_deliveries` | vessel_ref | vessel_id | Direct match |
| `bunker_inventory` | vessel_ref | vessel_id | Direct match |
| `fuel_lab_results` | vessel_reference | vessel_name | Name match |
| `certificates` | vessel_ref | vessel_id | Direct match |
| `cargo_manifest` | vessel_ref | vessel_id | Direct match |
| `reefer_container_status` | vessel_reference | vessel_name | Name match |
| `dangerous_goods_declarations` | vessel_ref | vessel_id | Direct match |
| `ballast_water_operations` | vessel_ref | vessel_id | Direct match |
| `emissions_daily` | vessel_ref | vessel_id | Direct match |
| `charterparty_obligations` | vessel_reference | vessel_name or vessel_id | Fuzzy match |
| `weather_route_forecasts` | vessel_ref | vessel_id | Direct match |
| `incident_near_miss` | vessel_ref | vessel_id | Direct match |
| `cyber_security_events` | vessel_reference | vessel_name | Name match |
| `fleet_messages` | vessel_reference | Mixed | Fuzzy match |
| `vendor_service_events` | vessel_ref | vessel_id | Direct match |
| `port_notices` | (linked via port_code) | port-level | Via port_call relationship |

### 3.3 Voyage Identity Resolution

| System Reference | Format | Resolution |
|---|---|---|
| voyage_id | VYG-001-2 | Canonical key |
| commercial_voyage_number | MN-2600-2 | Map via voyages.csv lookup |
| voyage_reference in cargo | Either format | Try both mappings |

---

## 4. Compound Exposure Detection Engine

Rule-based, explicit, and documented (per US-13 / C-EI-05). No opaque ML scoring.

### 4.1 Exposure Rules

| Rule ID | Name | Domain Signals Combined | Trigger Condition | Severity |
|---|---|---|---|---|
| EXP-01 | Maintenance + Port Revision | Open P1/P2 work order + port service window revised | Service vendor cannot attend due to revised ETA | HIGH |
| EXP-02 | Cert Expiry + Next Port | Certificate expires before next port arrival | Days remaining < 0 at port entry | CRITICAL |
| EXP-03 | Crew Change at Risk | Planned relief port ETA revised + crew rest threshold approaching | Relief port changed or delayed > 24h + rest hours < threshold | HIGH |
| EXP-04 | Bunker Discrepancy | Delivered ≠ received qty > 2% OR lab result exceeds exercise limit | Quantity mismatch or quality failure | HIGH |
| EXP-05 | Weather + Charter ETA | Weather-revised ETA exceeds charter laycan/notice deadline | ETA variance > notice_period_hours | HIGH |
| EXP-06 | Telemetry Trend + Maintenance | Engine parameter trending above threshold + related open work order | 3+ consecutive readings above threshold | MEDIUM |
| EXP-07 | Reefer Exception + Discharge Port | Reefer temperature exceedance + discharge port within 48h | supply_temp or return_temp outside setpoint ± tolerance | HIGH |
| EXP-08 | Cyber + Vendor Session | Cyber alert overlaps with active vendor remote session | Temporal overlap within 2h window | HIGH |
| EXP-09 | DG Segregation Conflict | DG items in adjacent stow positions violate compatibility matrix | IMDG class pair incompatible per reference matrix | CRITICAL |
| EXP-10 | Ballast Record Gap + Port Entry | Ballast records incomplete for next port with strict BWM requirements | Missing COMPLETED discharge/treatment record | HIGH |
| EXP-11 | Stale Evidence | No noon report, AIS, or telemetry for > configured threshold | Last data age > 12h (AIS), > 26h (noon), > 6h (telemetry) | MEDIUM |
| EXP-12 | Multi-Domain Compound | 3+ active HIGH/CRITICAL exposures on same vessel | Concurrent multi-domain stress | CRITICAL |

### 4.2 Decision Window Calculation

```
decision_window = min(
    time_to_next_port_entry,
    charter_notice_deadline,
    certificate_expiry_time,
    crew_relief_deadline,
    reefer_critical_time,
    ballast_compliance_deadline
) - current_time

If any input is ABSENT → flag "data-limited"
```

### 4.3 Attention Indicator Scoring

```
score = Σ (exposure_severity × domain_weight)
  where domain_weight:
    SAFETY/ENVIRONMENTAL = 1.0 (cannot be reduced)
    TECHNICAL = 0.9
    CREW = 0.9
    CARGO = 0.8
    COMMERCIAL = 0.7
    CYBER = 0.8
    DATA_INTEGRITY = 0.8

Constraint: safety/environmental exposures ALWAYS surface regardless of total score
```

---

## 5. Application Structure

### 5.1 Project Layout

```
fdss-app/
├── backend/
│   ├── main.py                    # FastAPI entry point
│   ├── config.py                  # App configuration
│   ├── database.py                # SQLite setup + schema
│   ├── data_loader.py             # CSV/JSONL ingestion + identity resolution
│   ├── ontology/
│   │   ├── __init__.py
│   │   ├── vessel.py              # Vessel, Voyage, PortCall entities
│   │   ├── evidence.py            # Evidence base class with provenance
│   │   ├── operations.py          # NoonReport, AIS, Telemetry
│   │   ├── maintenance.py         # WorkOrder, SparePart, VendorEvent
│   │   ├── crew.py                # CrewAssignment, RestRecord
│   │   ├── cargo.py               # CargoItem, ReeferStatus, DangerousGoods
│   │   ├── bunker.py              # BunkerDelivery, BunkerInventory, LabResult
│   │   ├── compliance.py          # Certificate, BallastOp, EmissionRecord
│   │   ├── commercial.py          # CharterObligation
│   │   ├── safety.py              # Incident, CyberEvent
│   │   ├── communication.py       # FleetMessage, PortNotice
│   │   ├── decision.py            # DecisionRecord
│   │   └── exposure.py            # CompoundExposure, AttentionIndicator
│   ├── identity/
│   │   ├── __init__.py
│   │   ├── vessel_resolver.py     # Vessel identity ACL
│   │   └── voyage_resolver.py     # Voyage identity ACL
│   ├── correlation/
│   │   ├── __init__.py
│   │   ├── engine.py              # Rule-based correlation engine
│   │   ├── rules.py               # Exposure rule definitions (EXP-01..12)
│   │   └── scoring.py             # Attention indicator calculation
│   ├── services/
│   │   ├── __init__.py
│   │   ├── fleet_service.py       # Fleet overview queries
│   │   ├── vessel_service.py      # Vessel detail + evidence drill-down
│   │   ├── decision_service.py    # Decision recording (append-only)
│   │   ├── safety_service.py      # DPA safety feed
│   │   ├── timeline_service.py    # Vessel timeline reconstruction
│   │   └── connectivity_service.py # Connectivity status
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── fleet.py               # GET /api/fleet/overview
│   │   ├── vessels.py             # GET /api/vessels/{id}/...
│   │   ├── decisions.py           # POST /api/decisions
│   │   ├── safety.py              # GET /api/safety/feed
│   │   └── system.py              # GET /api/system/status
│   └── auth/
│       ├── __init__.py
│       └── rbac.py                # Role-based access control
├── ui/
│   ├── app.py                     # Streamlit entry point + page routing
│   ├── pages/
│   │   ├── 1_Fleet_Overview.py    # US-01: Fleet table w/ attention indicator
│   │   ├── 2_Vessel_Detail.py     # US-06: Multi-domain evidence panel
│   │   ├── 3_Decision_Log.py      # US-21: Decision audit trail
│   │   ├── 4_Safety_Feed.py       # US-28: DPA safety event feed
│   │   └── 5_System_Status.py     # US-31/33: Connectivity + data freshness
│   └── components/
│       ├── provenance.py          # US-24: Provenance expander on values
│       ├── evidence.py            # US-25/26: Conflict badges, derived tooltips
│       ├── decision_form.py       # US-19/20: Decision + deferral recording
│       ├── timeline.py            # US-07: Plotly vessel timeline
│       ├── telemetry_chart.py     # Engine trend charts
│       └── filters.py             # US-03: Domain filter sidebar
├── data/ → symlink to ../../data/raw  # Points to challenge data
├── tests/
│   ├── test_identity_resolution.py
│   ├── test_exposure_rules.py
│   ├── test_decision_recording.py
│   ├── test_authority_boundaries.py
│   ├── test_data_quality.py
│   └── test_safety_feed.py
├── requirements.txt
└── README.md
```

### 5.2 API Endpoints

| Method | Endpoint | Feature | Auth Roles |
|--------|----------|---------|------------|
| GET | `/api/fleet/overview` | F1 — Fleet overview with attention indicators | ALL |
| GET | `/api/fleet/overview?domain=technical` | F1 — Domain-filtered view | ALL |
| GET | `/api/vessels/{id}` | F2 — Vessel summary | ALL |
| GET | `/api/vessels/{id}/evidence` | F2 — All evidence for vessel | ALL |
| GET | `/api/vessels/{id}/timeline` | F2 — Timeline reconstruction | ALL |
| GET | `/api/vessels/{id}/telemetry` | F2 — Engine telemetry trends | TECH_SUPT, FOC_OPS |
| GET | `/api/vessels/{id}/bunker` | F2 — Bunker reconciliation | PROCUREMENT, FOC_OPS |
| GET | `/api/vessels/{id}/crew` | F2 — Crew + rest hours | CREWING_MGR, DPA |
| GET | `/api/vessels/{id}/cargo` | F2 — Cargo + reefer + DG | CARGO_CTRL, FOC_OPS |
| GET | `/api/vessels/{id}/certificates` | F2 — Certificate status | MARINE_SUPT, DPA |
| GET | `/api/vessels/{id}/cyber` | F8 — Cyber event timeline | CYBER_ITOT, FLEET_DIR |
| GET | `/api/vessels/{id}/exposures` | F3 — Compound exposures | ALL |
| GET | `/api/vessels/{id}/weather` | F1 — Weather impact | MARINE_SUPT, FOC_OPS |
| GET | `/api/vessels/{id}/emissions` | F9 — Emissions evidence | ENV_COMPLIANCE |
| POST | `/api/decisions` | F4 — Record decision | ALL (with authority check) |
| POST | `/api/decisions/defer` | F4 — Record deferral | ALL (not safety by commercial) |
| GET | `/api/decisions?vessel_id=X` | F4 — Audit trail | DPA, FLEET_DIR |
| GET | `/api/safety/feed` | F6 — DPA safety event feed | DPA, FLEET_DIR |
| GET | `/api/safety/suppressions` | F6 — Suppression audit | DPA |
| GET | `/api/system/connectivity` | F7 — Connectivity status | ALL |
| POST | `/api/sync/decisions` | F7 — Sync offline decisions | ALL |

### 5.3 Database Schema (SQLite)

```sql
-- Immutable evidence store (ingested from CSV/JSONL)
-- Each table mirrors the source with added canonical_vessel_id + provenance

CREATE TABLE vessels (
    vessel_id TEXT PRIMARY KEY,
    vessel_name TEXT, imo_number TEXT, mmsi TEXT, call_sign TEXT,
    vessel_type TEXT, deadweight_tonnes REAL, gross_tonnage REAL,
    build_year INTEGER, flag_state TEXT, class_society TEXT,
    main_engine_model TEXT, primary_fuel TEXT, operating_status TEXT
);

-- ... (one table per source dataset, preserving ALL original fields)
-- All tables include:
--   canonical_vessel_id TEXT REFERENCES vessels(vessel_id)
--   source_system TEXT
--   source_identifier TEXT (original raw identifier)
--   ingested_at TEXT (receipt timestamp)

-- Decision recording (append-only, immutable)
CREATE TABLE decisions (
    decision_id TEXT PRIMARY KEY,
    vessel_id TEXT, condition_ref TEXT,
    decision_text TEXT, decision_type TEXT CHECK(decision_type IN ('PROCEED','DEFER','ESCALATE','REJECT')),
    evidence_ids TEXT, -- JSON array of evidence references
    authority_role TEXT, operator_id TEXT, operator_role TEXT,
    created_at TEXT, synced INTEGER DEFAULT 1
);

-- Exposure tracking (computed, refreshable)
CREATE TABLE exposures (
    exposure_id TEXT PRIMARY KEY,
    vessel_id TEXT, rule_id TEXT, rule_name TEXT,
    severity TEXT CHECK(severity IN ('LOW','MEDIUM','HIGH','CRITICAL')),
    domain_signals TEXT, -- JSON array
    evidence_ids TEXT, -- JSON array
    decision_window_minutes INTEGER,
    is_safety_category INTEGER DEFAULT 0,
    computed_at TEXT
);
```

---

## 6. Frontend Page Wireframes

### 6.1 Fleet Overview Page

```
┌────────────────────────────────────────────────────────────────────┐
│  [FDSS]  Fleet Decision Support System    [Role: FOC Operator ▼]  │
│  ══════════════════════════════════════════════════════════════════ │
│  [Connectivity: ● All Sources Online]                [⏰ 08:42 UTC]│
│                                                                    │
│  Domain Filter: [All] [Marine] [Technical] [Crew] [Cargo] [Env]   │
│                 [Cyber]                                            │
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  #  │ Vessel          │ Type      │ Attn │ Window │ Exposures│  │
│  │─────┼─────────────────┼───────────┼──────┼────────┼──────────│  │
│  │  1  │ 🔴 Maris Calypso │ CONTAINER │ 9.2  │ 4h 12m │ 3 CRIT  │  │
│  │  2  │ 🟠 Maris Borealis│ BULK      │ 7.8  │ 8h 45m │ 2 HIGH  │  │
│  │  3  │ 🟠 Maris Titan   │ TANKER    │ 6.5  │ 12h    │ 1 HIGH  │  │
│  │  4  │ 🟡 Maris Echo    │ CHEMICAL  │ 4.2  │ 24h    │ 1 MED   │  │
│  │  ...│ ...              │ ...       │ ...  │ ...    │ ...     │  │
│  │ 22  │ 🟢 Maris Luna    │ LNG       │ 1.1  │ 72h+   │ 0       │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                    │
│  Safety signals visible regardless of domain filter ⚠              │
│  [⚠ 2 vessels with stale evidence] [⚠ 1 vessel data-limited]     │
└────────────────────────────────────────────────────────────────────┘
```

### 6.2 Vessel Detail Page

```
┌────────────────────────────────────────────────────────────────────┐
│  ← Fleet │ Maris Calypso (VSL-003)  │ IMO: 9701027 │ CONTAINER   │
│  ══════════════════════════════════════════════════════════════════ │
│                                                                    │
│  ACTIVE EXPOSURES ──────────────────────────────────────────────── │
│  🔴 EXP-02: Certificate ISSC expires before Port Jebel Ali entry  │
│     Evidence: CERT-047 (expires 2026-06-10) + PC-VYG-003-2-ARR    │
│     Decision Window: 4h 12m │ Authority: MARINE_SUPT + CLASS      │
│     [Record Decision] [Defer] [Escalate to DPA]                   │
│                                                                    │
│  🟠 EXP-05: Weather-revised ETA exceeds charter notice deadline   │
│     Evidence: WF-088 + CP-014 │ Variance: +6h                    │
│     Decision Window: 8h │ Authority: CHARTERING_MGR               │
│     [Record Decision] [Defer]                                     │
│                                                                    │
│  EVIDENCE TABS ─────────────────────────────────────────────────── │
│  [Timeline] [Telemetry] [Bunker] [Crew] [Cargo] [Certs] [Notices] │
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  TIMELINE (synchronized time axis)                           │  │
│  │  Jun 8 ──●──────●──────●──────●──────●──── Jun 12           │  │
│  │          AIS    Noon   Port    WO     Cert                   │  │
│  │          pos    rpt    rev     due    exp                    │  │
│  │                                                              │  │
│  │  ● Planned: Dep Singapore 06-08 → Arr Jebel Ali 06-11      │  │
│  │  ● Revised: Arr Jebel Ali 06-11 14:00 (was 06-11 08:00)    │  │
│  │  ● Source: VOYAGE [VYG-003-2] updated 06-09T10:22Z          │  │
│  │                                                              │  │
│  │  Each point shows [ℹ Provenance] on hover:                  │  │
│  │  Source: VOYAGE │ Event: 2026-06-09T10:22Z                  │  │
│  │  Report: 2026-06-09T10:25Z │ Received: 2026-06-09T10:26Z   │  │
│  └──────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────┘
```

---

## 7. Implementation Phases

### Phase 1 — Data Foundation (Backend Core)
**Goal:** Ingest all data, resolve identities, store in SQLite with provenance

| Step | Task | Files |
|------|------|-------|
| 1.1 | Project scaffolding (FastAPI + Vite) | `backend/main.py`, `frontend/package.json` |
| 1.2 | Ontology classes (Pydantic models) | `backend/ontology/*.py` |
| 1.3 | SQLite schema creation | `backend/database.py` |
| 1.4 | Vessel identity resolver (ACL) | `backend/identity/vessel_resolver.py` |
| 1.5 | Voyage identity resolver | `backend/identity/voyage_resolver.py` |
| 1.6 | Data loader (all 25 datasets) | `backend/data_loader.py` |
| 1.7 | Provenance metadata on every record | Built into ingestion |
| 1.8 | Tests: identity resolution, data quality | `tests/test_identity_resolution.py` |

### Phase 2 — Evidence Correlation Engine
**Goal:** Compute compound exposures, attention indicators, decision windows

| Step | Task | Files |
|------|------|-------|
| 2.1 | Exposure rule definitions | `backend/correlation/rules.py` |
| 2.2 | Correlation engine | `backend/correlation/engine.py` |
| 2.3 | Attention indicator scoring | `backend/correlation/scoring.py` |
| 2.4 | Decision window calculation | `backend/correlation/engine.py` |
| 2.5 | Staleness detection | `backend/correlation/rules.py` |
| 2.6 | Tests: exposure rules, scoring | `tests/test_exposure_rules.py` |

### Phase 3 — API Layer
**Goal:** REST endpoints for fleet overview, vessel detail, decision recording

| Step | Task | Files |
|------|------|-------|
| 3.1 | Fleet overview endpoint | `backend/routers/fleet.py` |
| 3.2 | Vessel detail endpoints (all domains) | `backend/routers/vessels.py` |
| 3.3 | Decision recording (append-only) | `backend/routers/decisions.py` |
| 3.4 | Safety feed (DPA) | `backend/routers/safety.py` |
| 3.5 | RBAC middleware | `backend/auth/rbac.py` |
| 3.6 | Tests: authority boundaries | `tests/test_authority_boundaries.py` |

### Phase 4 — Streamlit UI
**Goal:** Streamlit multi-page app with fleet overview, vessel detail, decision recording, provenance

| Step | Task | Files |
|------|------|-------|
| 4.1 | App entry + role selector sidebar | `ui/app.py` |
| 4.2 | Fleet Overview page (table + filters) | `ui/pages/1_Fleet_Overview.py` |
| 4.3 | Vessel Detail page (tabs + timeline) | `ui/pages/2_Vessel_Detail.py` |
| 4.4 | Provenance expanders on all values | `ui/components/provenance.py` |
| 4.5 | Conflict badges + data quality badges | `ui/components/evidence.py` |
| 4.6 | Decision recording form | `ui/components/decision_form.py` |
| 4.7 | DPA Safety Feed page | `ui/pages/4_Safety_Feed.py` |
| 4.8 | Decision audit log page | `ui/pages/3_Decision_Log.py` |
| 4.9 | System status + data freshness | `ui/pages/5_System_Status.py` |

### Phase 5 — Testing & Assurance
**Goal:** Cover data contracts, domain rules, authority boundaries, degraded evidence

| Step | Task |
|------|------|
| 5.1 | Data contract tests (schema validation per source) |
| 5.2 | Exposure rule tests (each EXP-01..12 with positive/negative cases) |
| 5.3 | Authority boundary tests (safety cannot be suppressed by commercial) |
| 5.4 | Decision immutability tests |
| 5.5 | Staleness and missing data behavior tests |
| 5.6 | Conflict visibility tests (no silent merging) |
| 5.7 | Degraded mode tests (offline decision recording + sync) |

---

## 8. Key Constraints Verification Checklist

| Constraint | How Enforced |
|---|---|
| C-OA-01: Advisory only | No write-back endpoints; read-only data layer |
| C-OA-05: Human authority named | Every exposure/option includes `authority_role` |
| C-OA-06: No write-back | No endpoints modify source data; decision store is separate |
| C-EI-01: Timestamps preserved | event_time, report_time, receipt_time stored separately |
| C-EI-02: Source IDs preserved | `source_identifier` field on every record |
| C-EI-03: No silent merging | Conflicts displayed in parallel; `CONFLICTED` badge |
| C-EI-04: Missing = explicit | `ABSENT` classification; never defaults to normal |
| C-EI-05: Derived values transparent | Formula + inputs accessible on every derived value |
| C-SC-01: Safety > commercial | Safety domain weight = 1.0; safety events immune to commercial filter |
| C-SC-02: No safety suppression | DPA feed unfiltered; commercial cannot defer safety events |
| C-SP-01: Crew privacy | Only crew_ref + rank exposed; no name/passport/medical |
| C-SP-02: Cyber restricted | RBAC: cyber data visible only to CYBER_ITOT + FLEET_DIR |
| C-EN-01: Static data only | All data loaded from CSV/JSONL at startup |
| C-EN-02: Standalone demo | SQLite + local files; no external dependencies |

---

## 9. Open Decisions for Review

| # | Decision Point | Options | Recommendation |
|---|---|---|---|
| D1 | **Database** | SQLite vs. DuckDB | SQLite — zero dependency, sufficient for 13K records |
| D2 | **Charting library** | Plotly vs. Altair vs. Matplotlib | Plotly — interactive, Streamlit-native |
| D3 | **Map component** | st.map / pydeck vs. none | pydeck (optional) — vessel positions on map |
| D4 | **Auth simulation** | JWT mock vs. role dropdown | Sidebar role dropdown — simplest for demo |
| D5 | **Deployment** | `streamlit run` | Single command — simplest for repo demo |
| D6 | **Timezone handling** | python-dateutil vs. built-in | python-dateutil — handles mixed timezone formats |

---

*This design plan is ready for review. Upon approval, I will proceed with Phase 1 implementation.*
