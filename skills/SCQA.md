# SCQA-DDD-C4-ADR Decision Framework

## 1. Overview

A disciplined path from business ambiguity to deployable solution:

```text
Business ambiguity → SCQA (problem framing) → DDD (domain boundaries) → C4 (architecture) → ADR (decision record)
```

| Method | Answers | Output |
|---|---|---|
| **SCQA** | *Why* does this problem matter? What decision must be made? | Decision narrative |
| **DDD** | *What* business domain is modeled and where do boundaries exist? | Domain model and context map |
| **C4** | *How* is the solution structured? | Architecture diagrams (C1/C2/C3) |
| **ADR** | *Why* was this design chosen and what trade-offs were accepted? | Decision record |

---

## 2. SCQA Flow

### 2.1 Inputs

| Input | What to Gather |
|---|---|
| Business context | Objectives, workflows, operating model, operational constraints, value drivers |
| User workflow | How users work today, where friction exists, where intervention is needed |
| Constraints | Regulatory, technology, data, security, governance, organizational, timeline |
| Evidence | Metrics, logs, usage data, interview notes, process documentation |
| Stakeholder needs | Expectations of business, technology, compliance, risk, and operations stakeholders |

### 2.2 The Four Elements

| Element | Key Question | What It Does | Content |
|---|---|---|---|
| **S — Situation** | What is true today? | Establishes the baseline without jumping to solutions | Existing workflow, users, stakeholders, current business value, accepted reality |
| **C — Complication** | What makes the current state insufficient? | Identifies the real tension, not a superficial symptom | Friction or constraint, scale/speed/trust/risk issue, broken value flow, business consequence |
| **Q — Question** | What decision must now be made? | Converts the problem into an actionable, technology-neutral decision | Desired outcome, critical constraint, named decision owner |
| **A — Answer** | What intervention should be deployed? | Defines a bounded, testable response | Solution scope, human + AI responsibilities, guardrails and controls, measurable outcomes |

### 2.3 Validation Loop

After the Answer, every intervention must follow through:

```text
Pilot scope → Evidence contract → Adoption metrics → Trust and risk checks → Business impact
```

### 2.4 Why SCQA Works

- **Clarifies the real problem** — separates facts, friction, decision need, and solution response.
- **Connects story to decision** — converts narrative context into an explicit decision path.
- **Prevents solution-first thinking** — proves business need before prescribing tools.
- **Makes interventions testable** — forces measurable outcomes and validation criteria.

> SCQA turns ambiguity into a clear, bounded, evidence-backed deployment narrative.

---

## 3. SCQA → DDD Integration

**DDD** structures the business domain that SCQA identified. SCQA explains *why* the problem matters; DDD explains *what* must be modeled to solve it.

### 3.1 Mapping

| SCQA Element | DDD Connection | Output |
|---|---|---|
| **Situation** | Identifies current business workflow and domain reality | Domain landscape, actors, workflows, policies, domain events |
| **Complication** | Reveals boundary friction, model ambiguity, ownership gaps | Candidate subdomains, inconsistent language, integration issues |
| **Question** | Frames the domain decision | Which bounded context owns the capability? What domain model is required? |
| **Answer** | Defines target domain model and context boundaries | Bounded context canvas, context map, core/supporting/generic subdomain split |

### 3.2 Why SCQA Must Precede DDD

DDD becomes too technical without a clear problem frame. SCQA grounds domain modeling in business significance.

Instead of starting with *"We need a GenAI service for document extraction"*, SCQA reframes:

> *"Operations teams cannot consistently extract review-critical evidence from documents fast enough to support downstream decisions."*

DDD then identifies: core domain (decisioning), supporting domains (ingestion, extraction, review workflow), generic domains (identity, notification, storage), and bounded contexts.

### 3.3 DDD Questions Triggered by SCQA

- What domain or subdomain does the problem belong to?
- Is this a core differentiating capability or a supporting workflow?
- Which business terms require precise definitions (ubiquitous language)?
- Where does language change across stakeholder groups?
- Which workflow boundaries should become bounded contexts?
- Which teams or systems own each context?
- Which domain events matter?
- Which rules must remain deterministic and auditable?
- Which parts suit AI assistance versus rule-based processing?

---

## 4. SCQA → C4 Integration

**C4** visualizes the architecture that DDD's bounded contexts define. It uses four hierarchical levels:

```text
C1 — System Context → C2 — Container → C3 — Component → C4 — Code
```

### 4.1 Mapping

| SCQA Element | C4 Connection | Output |
|---|---|---|
| **Situation** | Defines current system landscape and users | C1 System Context diagram |
| **Complication** | Shows architectural bottlenecks, integration gaps, trust constraints | Current-state C1/C2 with pain points |
| **Question** | Defines the architecture decision scope | Which system/container/component must change? |
| **Answer** | Shows the proposed architecture intervention | Target-state C1/C2/C3 with AI capability, guardrails, observability |

### 4.2 How DDD Feeds C4

| DDD Artifact | C4 Representation |
|---|---|
| Domain | System landscape or capability grouping |
| Subdomain | System or container grouping |
| Bounded context | System, container, or service boundary |
| Aggregate | Component within a bounded context |
| Domain event | Interaction between systems/components |
| Ubiquitous language | Naming standard for C4 elements |
| Context map | Integration view across systems/containers |

### 4.3 C4 Questions Triggered by SCQA and DDD

- Which users and systems are in scope?
- Where will the AI capability be introduced (system, container, component, or embedded)?
- Which data sources are used and which systems remain systems of record?
- Where does human review occur?
- Where are guardrails, policy checks, audit logs, and observability?
- Which interactions are sync, async, event-driven, or batch?

---

## 5. SCQA → ADR Integration

**ADR** captures the reasoning produced by SCQA, DDD, and C4. It is the governance layer preserving *why* a solution was selected.

### 5.1 Mapping

| SCQA Element | ADR Section | Content |
|---|---|---|
| **Situation** | Context | Current business/system state, stakeholders, constraints |
| **Complication** | Decision drivers | Pain points, risks, compliance requirements |
| **Question** | Decision to be made | The specific architectural question |
| **Answer** | Decision outcome | Selected option, rationale, consequences, guardrails, success criteria |

### 5.2 Why ADR Comes Last

ADR should capture the reasoning generated by the entire chain:

- SCQA provides the **decision narrative**
- DDD provides the **domain boundary rationale**
- C4 provides the **architecture structure**
- ADR preserves the **decision logic and trade-offs**

### 5.3 ADR Questions Triggered by SCQA, DDD, and C4

- What decision is being made and what triggered it?
- What domain boundaries are relevant?
- Which architecture views show the proposed design?
- What options were considered and why was this one chosen?
- What trade-offs and risks are accepted?
- What metrics will validate success?
- What would cause this decision to be revisited?

---

## 6. End-to-End Workflow

| Step | Method | Activity | Output |
|---|---|---|---|
| 1 | Discovery | Gather workflow evidence, interviews, process maps, constraints | Evidence pack |
| 2 | SCQA | Convert ambiguity into a structured decision narrative | Situation, complication, question, answer |
| 3 | DDD | Identify domain, subdomains, ubiquitous language, bounded contexts, ownership | Domain model and context map |
| 4 | C4 | Convert domain boundaries into architecture views | C1/C2/C3 diagrams |
| 5 | ADR | Record selected decision, options, trade-offs, consequences, success metrics | Decision record |
| 6 | Validation | Pilot, measure adoption, evaluate trust/risk controls, validate business impact | Evidence-backed delivery report |

---

## 7. Practical Example: AI-Assisted Clinical Document Review

### 7.1 SCQA

| Element | Description |
|---|---|
| **Situation** | Clinical operations teams review protocol documents to extract study setup information. Current review depends on manual interpretation by domain experts. |
| **Complication** | Review cycles are slow, evidence is scattered across long documents, reviewers interpret inconsistently, and regulated workflows require traceability and human accountability. |
| **Question** | Should an AI-assisted document review capability be introduced to accelerate study setup while maintaining evidence traceability, explainability, and human approval? |
| **Answer** | Introduce a human-in-the-loop AI review assistant that extracts candidate evidence, links recommendations to source text, applies guardrails, captures reviewer decisions, and logs audit evidence. |

### 7.2 DDD View

| DDD Element | Example |
|---|---|
| Domain | Clinical trial operations |
| Core subdomain | Study setup decisioning |
| Supporting subdomain | Clinical document interpretation |
| Generic subdomain | Identity, access management, notification, file storage |
| Bounded contexts | Document ingestion, evidence extraction, study setup review, audit trail, configuration management |
| Ubiquitous language | Protocol, study setup, evidence snippet, reviewer decision, recommendation, confidence score, audit trail |
| Domain events | Document uploaded, evidence extracted, recommendation generated, reviewer approved/rejected, audit record created |

### 7.3 C4 View

**C1 — System Context**

```text
Clinical Reviewer → AI Study Setup Assistant → Document Repository
Clinical Reviewer → AI Study Setup Assistant → Study Setup System
Compliance Reviewer → Audit Evidence Store
AI Study Setup Assistant → Identity Provider
AI Study Setup Assistant → Model Gateway / LLM Service
```

**C2 — Container View**

```text
AI Study Setup Assistant
├── Web Review UI
├── Document Ingestion Service
├── Evidence Extraction Service
├── AI Recommendation Service
├── Human Review Workflow Service
├── Guardrail and Policy Service
├── Audit Logging Service
└── Evidence Store / Metadata Store
```

**C3 — Component View (AI Recommendation Service)**

```text
AI Recommendation Service
├── Prompt Orchestrator
├── Retrieval Component
├── Recommendation Generator
├── Confidence Scoring Component
├── Evidence Citation Mapper
├── Safety and Policy Filter
└── Evaluation Logger
```

### 7.4 ADR

```markdown
# ADR-001: Introduce Human-in-the-Loop AI Study Setup Assistant

## Status
Accepted

## Context
Clinical operations teams manually review study documents to extract setup-relevant information. Review effort is increasing, traceability is required, and delays affect delivery timelines.

## Decision Drivers
- Reduce manual review effort
- Preserve human accountability
- Provide evidence-backed recommendations
- Maintain auditability and compliance readiness
- Avoid fully automated decisioning for regulated steps

## Options Considered
1. Continue manual review
2. Fully automate extraction and study setup updates
3. Human-in-the-loop AI recommendations with evidence citations

## Decision
Option 3: human-in-the-loop AI recommendations with evidence citations, reviewer approval, policy guardrails, and audit logs.

## Consequences
Positive: faster review cycles, better evidence traceability, improved reviewer productivity, safer adoption through human approval.

Negative: requires reviewer workflow redesign, continuous evaluation, audit log storage/governance, quality drift monitoring.

## Validation Metrics
- Reviewer time saved
- Recommendation acceptance rate
- Evidence citation accuracy
- Override rate
- Audit completeness
- User adoption
```

---

## 8. Artifact Map

| Question | Artifact | Method |
|---|---|---|
| Why does this problem matter? | Decision narrative | SCQA |
| What is true today? | Situation statement | SCQA |
| What is broken? | Complication statement | SCQA |
| What decision must be made? | Decision question | SCQA / ADR |
| What domain is affected? | Domain/subdomain map | DDD |
| Where should boundaries be drawn? | Bounded context map | DDD |
| What language must be standardized? | Ubiquitous language glossary | DDD |
| How is the system structured? | C1/C2/C3 diagrams | C4 |
| Where is the AI capability placed? | Container/component view | C4 |
| Why was this design chosen? | Decision record | ADR |
| What trade-offs were accepted? | Options and consequences | ADR |
| How will success be measured? | Evidence contract and metrics | SCQA / ADR |

---

## 9. Templates

### 9.1 SCQA Template

```markdown
# SCQA Problem Frame

## Situation
What is true today?

## Complication
What makes the current state insufficient?

## Question
What decision must now be made?

## Answer
What bounded intervention should be deployed?

## Evidence
What observations, metrics, or stakeholder inputs support this frame?

## Success Metrics
How will the proposed answer be validated?
```

### 9.2 DDD Template

```markdown
# DDD Domain Frame

## Business Domain

## Subdomains
- Core:
- Supporting:
- Generic:

## Bounded Contexts

## Ubiquitous Language

## Domain Events

## Context Relationships

## Ownership
```

### 9.3 C4 Template

```markdown
# C4 Architecture Frame

## C1 — System Context
Users, external systems, and high-level system boundary.

## C2 — Container View
Major deployable or executable building blocks.

## C3 — Component View
Internal components within key containers.

## C4 — Code View (Optional)
Implementation-level details for complex or critical components.

## Trust, Risk, and Governance Controls
Security, privacy, auditability, observability, and human approval points.
```

### 9.4 ADR Template

```markdown
# ADR-NNN: Title

## Status
Proposed / Accepted / Superseded / Deprecated

## Context
What situation and complication led to this decision?

## Decision Question
What decision must be made?

## Options Considered
1. Option A
2. Option B
3. Option C

## Decision
What option was selected?

## Rationale
Why was this option selected?

## Consequences
Positive and negative effects.

## Trade-offs
What was accepted or deferred?

## Validation Metrics
How will success be measured?

## Related Artifacts
- SCQA frame:
- DDD context map:
- C4 diagram:
- Evidence pack:
```

---

## 10. Checklist

### SCQA

- [ ] Situation is fact-based
- [ ] Complication is linked to business impact
- [ ] Question is decision-oriented and technology-neutral
- [ ] Answer is bounded, measurable, and deployable
- [ ] Human and AI responsibilities are explicit
- [ ] Guardrails and controls are included

### DDD

- [ ] Affected domain is identified
- [ ] Core, supporting, and generic subdomains are separated
- [ ] Bounded contexts are named with clear ownership
- [ ] Ubiquitous language is documented
- [ ] Domain events and context relationships are identified

### C4

- [ ] System context shows users and external systems
- [ ] Key containers are identified
- [ ] AI capability is placed at the right architectural level
- [ ] Data flows and dependencies are explicit
- [ ] Guardrails, audit logging, observability, and review points are visible

### ADR

- [ ] Decision is specific
- [ ] Options considered are documented
- [ ] Trade-offs and consequences are explicit
- [ ] Validation metrics are defined
- [ ] Related SCQA, DDD, and C4 artifacts are linked

---

## 11. References

- C4 model: https://c4model.com/ | FAQ: https://c4model.com/diagrams/faq
- ADR: https://adr.github.io/ | Azure WAF ADR: https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record
- DDD: Martin Fowler — [Bounded Context](https://martinfowler.com/bliki/BoundedContext.html) | [Bounded Context Canvas](https://github.com/ddd-crew/bounded-context-canvas) | [Context Mapping](https://github.com/ddd-crew/context-mapping)
