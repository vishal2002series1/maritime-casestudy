# Operating Model and Data Landscape

## Fleet Operations Centre

The shore centre operates continuously and includes marine operations, technical management, crewing, procurement, compliance, emissions, chartering support and IT/OT security.

## Shipboard authority

The Master retains command of the vessel. Chief Engineers and responsible shipboard officers control technical and operational execution within the company's safety-management system and applicable authority.

## Typical current workflow

1. Vessel and external systems publish reports, messages and alerts.
2. Separate teams update local trackers.
3. An operator identifies an exception.
4. Teams reconcile the vessel, voyage, time and source involved.
5. Marine, technical, crew, cargo, compliance and commercial personnel assess their own constraints.
6. The Master and authorized shore roles decide what action is appropriate.
7. Execution occurs through existing shipboard and shore systems.
8. The final rationale is often distributed across email, chat and ticketing systems.

## Source-system characteristics

| Source family | Typical strength | Typical weakness |
|---|---|---|
| Vessel noon reports | Operational context and officer commentary | Manual entry and reporting delay |
| AIS/position feeds | Frequent movement evidence | Gaps, duplicates and identity variation |
| Engine telemetry | High-frequency machinery evidence | Sensor context and calibration uncertainty |
| Planned maintenance | Work status and due dates | Work completion may be reported late |
| Crew systems | Assignments and qualifications | Shore data may lag shipboard reality |
| Port-agent notices | Local operational changes | Free-text, local time and revisions |
| Chartering systems | Commercial obligations | Different meaning of ETA and performance |
| Cargo systems | Manifest and special handling | Late amendments and source ownership |
| Environmental systems | Fuel and emissions evidence | Unit, boundary and voyage allocation differences |
| Cyber logs | Digital activity and access evidence | Weak linkage to operational consequence |

## Architectural implication to investigate

The challenge is not merely to aggregate dashboards. Participants must decide how identity, time, authority, provenance, conflict, uncertainty and domain ownership should be represented.
