# Participant Mission

## Objective

Investigate the MarisNova evidence, define the bounded intervention and develop a fleet-management decision-support application.

The repository does not tell participants which vessels, voyages or events matter most.

## Mandatory participant work

### Discover

- understand the fleet, operating window and source systems;
- identify material data-quality and identity problems;
- reconstruct vessel, voyage and port-call timelines;
- identify stakeholder decisions and authority boundaries;
- separate facts, derivations, assumptions and open questions.

### Frame with SCQA

- establish the operating situation;
- describe the complication using evidence;
- formulate a bounded decision or engineering question;
- propose a capability-level answer;
- define measurable outcomes and exclusions.

### Model with DDD

- classify core, supporting and generic subdomains;
- define ubiquitous language;
- identify domain events, aggregates, invariants and policies;
- derive bounded contexts;
- create and defend a context map;
- identify where source-specific anti-corruption layers are required.

### Structure with C4

- create a system-context view;
- design container responsibilities;
- create component views for the most critical decision workflow;
- show trust, authority, connectivity and data boundaries;
- map C4 elements to domain boundaries.

### Decide with ADRs

Record major choices involving identity, event time, source translation, rules, analytics, persistence, offline/degraded operation, security, audit and integration.

### Build and evaluate

Develop an application that allows an authorized user to investigate a fleet-level concern, inspect vessel evidence, understand uncertainty, compare bounded options and record a human decision.

## Required deliverables

1. Evidence and assumption register.
2. SCQA narrative.
3. Domain landscape.
4. Ubiquitous language.
5. Bounded-context canvases.
6. Context map.
7. C4 diagrams.
8. At least five ADRs.
9. Application and tests.
10. Evaluation report.
11. Executive proposal.

## Explicit exclusions

Participants are not asked to create:

- an autonomous vessel;
- a navigation or collision-avoidance system;
- a machinery-control system;
- a statutory compliance engine;
- a cargo or dangerous-goods approval engine;
- a charterparty legal determination engine;
- a production integration with maritime systems.
