# ADR Generation Instructions

> **Purpose:** Use these instructions as a reusable template/prompt to generate Architecture Decision Records (ADRs) for any system, platform, or solution.

---

## Instruction 1: Identify the Decision Trigger

Before writing an ADR, confirm the decision meets at least one of these criteria:

- Selects a technology, framework, protocol, or pattern over alternatives
- Defines integration strategy between systems or services
- Establishes data flow, ownership, or residency boundaries
- Sets security, compliance, or governance constraints
- Determines agent/tool autonomy boundaries or human-in-the-loop gates
- Introduces or removes a significant dependency
- Changes deployment topology, scaling strategy, or operational model

> **Rule:** If a decision does not constrain future choices or create irreversible consequences, it does not need an ADR.

---

## Instruction 2: Assign Metadata

Every ADR must begin with the following header block:

```markdown
## ADR-{PREFIX}-{SEQ}: {Concise Decision Title}

| Field          | Value                              |
|----------------|------------------------------------|
| **ADR ID**     | ADR-{PREFIX}-{SEQ}                 |
| **Status**     | Proposed | Accepted | Deprecated | Superseded |
| **Date**       | YYYY-MM-DD                         |
| **Owner**      | {Role or individual}               |
| **Stakeholders** | {Comma-separated roles/teams}   |
| **System**     | {Application/platform name}        |
| **Domain**     | {Business domain}                  |
| **Priority**   | Critical | High | Medium | Low    |
| **Supersedes** | {ADR ID if replacing a prior decision} |
| **Related**    | {Comma-separated ADR IDs}          |
```

**Naming Convention:**
- `{PREFIX}` = project/system abbreviation (e.g., `FMCG`, `PLT`, `RAG`)
- `{SEQ}` = zero-padded sequential number (e.g., `01`, `02`)

---

## Instruction 3: Write the Context Section

Describe the forces acting on the decision. Address ALL applicable dimensions:

| Dimension | Guiding Question |
|-----------|-----------------|
| **Problem** | What specific problem or gap does this decision address? |
| **Constraints** | What technical, budgetary, timeline, or regulatory constraints exist? |
| **Assumptions** | What assumptions are being made that could invalidate this decision if wrong? |
| **Drivers** | What business objectives, NFRs, or external forces drive this decision? |
| **Current State** | What exists today that is insufficient or being replaced? |
| **Compliance** | Are there regulatory, legal, or governance requirements influencing the decision? |
| **Dependencies** | What upstream/downstream systems or teams are affected? |

**Format:** Write 3-8 sentences as a narrative paragraph. Do not use bullet lists in the Context section—force a cohesive explanation.

**Example:**
> The FMCG Command Center orchestrates multiple specialist agents that analyze retailer, supply chain, quality, and financial signals in parallel. A sequential pipeline would introduce unacceptable latency for real-time decision support and prevent cross-functional correlation of insights. The architecture must support concurrent execution while maintaining a single source of truth for the consolidated decision bundle. Regulatory requirements demand full traceability of which agent contributed which recommendation.

---

## Instruction 4: Document Alternatives Considered

List **at minimum 2 alternatives** (including the chosen option). For each, provide:

```markdown
### Options Evaluated

| # | Option | Description |
|---|--------|-------------|
| 1 | {Option Name} | {One-line summary} |
| 2 | {Option Name} | {One-line summary} |
| 3 | {Option Name} | {One-line summary} |
```

For non-trivial decisions, include a **Decision Evaluation Matrix**:

```markdown
### Evaluation Matrix

| Criterion        | Weight | Option 1 | Option 2 | Option 3 |
|------------------|--------|----------|----------|----------|
| {Criterion 1}    | {1-5}  | {1-5}    | {1-5}    | {1-5}    |
| {Criterion 2}    | {1-5}  | {1-5}    | {1-5}    | {1-5}    |
| {Criterion 3}    | {1-5}  | {1-5}    | {1-5}    | {1-5}    |
| **Weighted Total**|        | {score}  | {score}  | {score}  |
```

**Common Evaluation Criteria:** Cost, Scalability, Security, Complexity, Maintainability, Team Expertise, Vendor Lock-in, Time-to-Market, Observability, Compliance Alignment.

---

## Instruction 5: State the Decision

Write the decision as a clear, unambiguous declaration. Use this structure:

```markdown
### Decision

**We will** {action verb} {specific architectural choice}.

**Because** {primary rationale in one sentence}.

**This means** {immediate architectural implication}.
```

**Rules:**
- One decision per ADR. Never bundle multiple decisions.
- Use active voice and present tense.
- Be specific enough that an engineer can act on it without further clarification.

**Example:**
> **We will** use fan-out/fan-in with a supervisor agent and shared blackboard workspace for multi-agent orchestration.
>
> **Because** parallel specialist analysis reduces response latency and enables cross-functional signal correlation.
>
> **This means** all agents write to a shared state object, the supervisor controls fan-out dispatch and fan-in aggregation, and no agent may directly invoke another agent.

---

## Instruction 6: Document Consequences

Separate consequences into four categories:

```markdown
### Consequences

**Benefits:**
- {Positive outcome 1}
- {Positive outcome 2}

**Trade-offs:**
- {Cost, limitation, or compromise accepted}
- {Complexity introduced}

**Risks:**
- {What could go wrong}
- {Mitigation strategy if known}

**Obligations:**
- {Operational requirement imposed by this decision}
- {Future work required to maintain this decision}
```

**Rules:**
- Every ADR must have at least one item in Benefits, Trade-offs, and Obligations.
- Be honest about trade-offs. An ADR with no trade-offs is incomplete.
- Link risks to mitigations where possible.

---

## Instruction 7: Add Governance Controls (When Applicable)

For decisions involving autonomous systems, AI agents, or sensitive operations, add:

```markdown
### Governance & Guardrails

| Control | Description |
|---------|-------------|
| **Approval Gate** | {What requires human approval before execution} |
| **Autonomy Boundary** | {What the system may do without human intervention} |
| **Escalation Trigger** | {Conditions that force escalation to a human} |
| **Audit Requirement** | {What evidence must be captured and retained} |
| **Review Cadence** | {When this decision should be reassessed} |
```

---

## Instruction 8: Link and Cross-Reference

Every ADR should declare relationships:

```markdown
### Related Decisions
- **Depends on:** ADR-{ID} – {title}
- **Constrains:** ADR-{ID} – {title}
- **Supersedes:** ADR-{ID} – {title}
- **Influenced by:** ADR-{ID} – {title}
```

---

## Instruction 9: Validate Before Finalizing

Run this checklist before marking an ADR as Accepted:

- [ ] Decision addresses exactly one architectural concern
- [ ] Context explains WHY, not just WHAT
- [ ] At least 2 alternatives were evaluated
- [ ] Trade-offs are explicitly stated (no decision is free)
- [ ] Consequences include operational obligations
- [ ] Status is set correctly
- [ ] Metadata fields are complete
- [ ] Related ADRs are linked
- [ ] An engineer unfamiliar with the system could understand the decision and its rationale
- [ ] Decision is specific enough to be testable or verifiable

---

## Full ADR Output Template

Use this as the final rendering format when generating an ADR:

```markdown
## ADR-{PREFIX}-{SEQ}: {Title}

| Field          | Value          |
|----------------|----------------|
| **Status**     | {status}       |
| **Date**       | {date}         |
| **Owner**      | {owner}        |
| **Stakeholders** | {stakeholders} |
| **System**     | {system}       |
| **Domain**     | {domain}       |
| **Priority**   | {priority}     |
| **Related**    | {related ADRs} |

### Context

{Narrative paragraph: 3-8 sentences covering problem, constraints, assumptions, drivers, current state, and compliance considerations.}

### Options Evaluated

| # | Option | Description |
|---|--------|-------------|
| 1 | {name} | {summary}   |
| 2 | {name} | {summary}   |

### Decision

**We will** {action}.

**Because** {rationale}.

**This means** {implication}.

### Consequences

**Benefits:**
- {benefit}

**Trade-offs:**
- {trade-off}

**Risks:**
- {risk} → Mitigation: {mitigation}

**Obligations:**
- {obligation}

### Governance & Guardrails (if applicable)

| Control | Description |
|---------|-------------|
| Approval Gate | {description} |
| Autonomy Boundary | {description} |
| Escalation Trigger | {description} |
| Audit Requirement | {description} |
| Review Cadence | {description} |

### Related Decisions

- {relationship type}: ADR-{ID} – {title}
```

---

## Generation Prompt (Copy-Paste Ready)

Use this prompt to generate an ADR from minimal input:

> **Input Required:**
> 1. What decision was made? (one sentence)
> 2. What problem does it solve? (one sentence)
> 3. What alternatives were considered? (list)
> 4. What system/project is this for? (name)
> 5. What are the key constraints? (list)
>
> **Instruction:** Generate a complete ADR following the ADR Generation Instructions template. Include metadata, context narrative, evaluation matrix (if 3+ options), decision statement in "We will / Because / This means" format, consequences with all four categories (Benefits, Trade-offs, Risks, Obligations), and governance controls if the decision involves autonomous execution, sensitive data, or compliance boundaries.

---

## ADR Anti-Patterns to Avoid

| Anti-Pattern | Why It Fails |
|--------------|--------------|
| Decision without alternatives | No evidence of evaluation; appears arbitrary |
| Context that only restates the decision | Fails to explain WHY |
| No trade-offs listed | Every decision has costs; omitting them erodes trust |
| Multiple decisions in one ADR | Makes status tracking and superseding impossible |
| Written months after the decision | Context is lost; rationale is reconstructed, not recorded |
| Vague language ("we might", "potentially") | ADR must be definitive; use Proposed status for uncertainty |
| No review date | Decisions rot; technology evolves; reassessment is mandatory |
