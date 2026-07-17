# Case Study: MarisNova Fleet Continuity and Voyage Assurance

## 1. Organization

**MarisNova Fleet Services** is a fictional third-party ship-management company responsible for a mixed fleet of container vessels, bulk carriers, product tankers, chemical tankers, roll-on/roll-off ships and gas carriers.

The company manages technical operations, marine operations, crewing, procurement, planned maintenance, compliance, emissions reporting and shore support. Vessel owners, charterers, cargo interests, port agents, class organizations, flag administrations, terminals, bunker suppliers and insurers retain separate responsibilities and incentives.

The fleet trades across fictional ports in several regions and time zones.

## 2. Operating situation

MarisNova's Fleet Operations Centre receives information from:

- vessel noon reports;
- AIS and position feeds;
- voyage-management and chartering systems;
- port agents and terminals;
- weather-routing providers;
- planned-maintenance systems;
- engine and equipment telemetry;
- bunker-management and laboratory systems;
- crew-management and hours-of-rest records;
- cargo, reefer and dangerous-goods systems;
- certificate and survey registers;
- ballast-water records;
- emissions and fuel-consumption reporting;
- cyber and remote-support logs;
- email, chat and spreadsheet trackers.

These sources do not use one shared identifier, update cadence, timezone convention or definition of operational status.

## 3. Compound disruption

During the supplied operating window, several events occur across the fleet:

- a severe weather system alters routes and port arrival sequences;
- multiple ports revise berth windows, draft restrictions and service availability;
- bunker deliveries and laboratory results arrive at different times;
- vessel-condition signals require technical interpretation;
- maintenance work, spare-part availability and port opportunities compete;
- crew-change plans and rest-hour exposure become difficult to reconcile;
- cargo and reefer exceptions emerge;
- dangerous-goods, ballast-water and certificate evidence requires review;
- charterparty commitments and customer ETAs tighten;
- emissions performance is affected by weather, speed and waiting time;
- ship-to-shore synchronization becomes intermittent;
- a remote vendor-support activity overlaps with unusual digital events.

No single source provides a reliable fleet-wide answer.

## 4. Current problem

Fleet teams use separate work queues and hold frequent calls to reconcile data. A vessel may appear operationally normal in one system and exposed in another. Commercial urgency can conflict with technical, safety, environmental, crewing and port constraints.

The company cannot reliably answer, early enough:

- which vessels need immediate cross-functional review;
- what the controlling evidence is;
- whether the evidence is current and internally consistent;
- what options are feasible;
- which party has authority to decide;
- how one decision may affect later ports, cargo, maintenance, crew or emissions;
- whether the organization learned from the intervention.

## 5. Participant challenge

Participants are appointed as an AI Forward Deployed Engineering team.

They must investigate the supplied evidence and independently determine the true decision problem. They must then use SCQA, DDD, C4 and ADRs to propose and develop a bounded application.

The application must support human decision-making without taking control of a vessel, issuing navigational advice, approving technical fitness, determining legal compliance or executing transactions in operational systems.

## 6. Required outcomes

Participants must produce:

1. an evidence-backed SCQA decision narrative;
2. a domain landscape and ubiquitous language;
3. bounded contexts and a context map;
4. C4 architecture views;
5. architectural decision records;
6. a working application;
7. tests and evaluation evidence;
8. an executive solution proposal.

## 7. Difficulty of the case

The case combines:

- fleet-wide prioritization and vessel-level investigation;
- time-series and event data;
- planned and unplanned work;
- safety, environmental, security and commercial constraints;
- different vessel types and operating profiles;
- incomplete, duplicated, delayed and conflicting evidence;
- different decision authorities ashore and onboard;
- cascading effects across voyages and ports;
- human workload during degraded communications.

Participants must not assume that the most commercially visible problem is the most important problem.
