# MarisNova Maritime Fleet Management Challenge

**Challenge type:** SCQA → DDD → C4 → ADR → solution proposal → application development  
**Domain:** Maritime fleet management  
**Mode:** Challenge-only repository with synthetic operational evidence  
**Version:** 1.0.0

## What participants receive

This repository contains a fictional but operationally realistic maritime fleet-management case, stakeholder evidence, constraints, blank analysis and architecture templates, challenge prompts, and a multi-domain synthetic dataset.

It deliberately contains:

- no solution proposal;
- no answer key;
- no reference risk score;
- no list of high-risk vessels or voyages;
- no disclosed anomaly counts;
- no completed SCQA;
- no predefined bounded contexts;
- no target C4 architecture;
- no completed ADRs;
- no application code;
- no canonical identifier map.

Participants must investigate the evidence, frame the real problem, derive the domain model, make architectural decisions, propose an intervention, and build an application using a technology stack of their choice.

## Core challenge

MarisNova Fleet Services manages a mixed international fleet during a compound disruption involving weather, ports, vessel condition, maintenance, fuel, crew, cargo, compliance, emissions, charter obligations, data quality and cyber risk.

Participants must determine:

> Which vessels and voyages require attention, what evidence supports that conclusion, which decisions are time-critical, which authorities must be involved, and what bounded digital intervention should be developed?

## Suggested starting sequence

1. Read `case-study/00_executive_case.md`.
2. Read the evidence documents in `case-study/`.
3. Inspect `data/DATASET_MANIFEST.md` and `data/reference/data_dictionary.csv`.
4. Analyse the raw datasets without assuming they are complete or mutually consistent.
5. Complete the SCQA, DDD, C4 and ADR artifacts.
6. define the application and acceptance criteria.
7. build and evaluate the application in your selected stack.
8. produce the final solution proposal.

## Repository map

```text
MarisNova_Maritime_Fleet_Management_Challenge_v1.0.0/
├── case-study/                 # Operational case and participant brief
├── data/
│   ├── raw/                    # Synthetic fleet evidence
│   └── reference/              # Definitions and fictional policy extracts
├── docs/                       # Execution guidance and repository map
├── prompts/                    # Sequential challenge prompts
├── templates/                  # Blank SCQA, DDD, C4, ADR and proposal artifacts
└── participant-outputs/        # Empty folders for participant deliverables
```

## Safety and legal boundary

This is training material. It must not be used for live navigation, voyage planning, vessel control, safety management, statutory compliance, cargo acceptance, dangerous-goods stowage, crew fitness, technical release, pollution control or commercial claims.
