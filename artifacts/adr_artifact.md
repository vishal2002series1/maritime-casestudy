# Architecture Decision Records

## ADR-FDSS-01: Data Provenance and Integrity Management

| Field | Value |
|---|---|
| **ADR ID** | ADR-FDSS-01 |
| **Status** | Proposed |
| **Date** | 2026-07-15 |
| **Owner** | Lead Product Manager |
| **Stakeholders** | Data Engineering Team, Compliance Team |
| **System** | Fleet Decision Support System (FDSS) |
| **Domain** | Fleet Operations |
| **Priority** | Critical |
| **Related** | ADR-FDSS-02, ADR-FDSS-03 |

### Context

The FDSS must aggregate data from over 20 distinct source systems, each with its own identifiers, update cadences, and operational definitions. This diversity creates challenges in maintaining data integrity and provenance. The system must ensure that every data point displayed carries its source system, original identifier, event timestamp, report timestamp, and receipt timestamp. Conflicting records must remain visible to prevent silent data resolution, which could lead to operational risks. The need for traceability and compliance with safety and environmental regulations drives the requirement for robust data provenance management.

### Options Evaluated

| # | Option | Description |
|---|---|---|
| 1 | Immutable Data Store | Use an immutable data store to ensure that all incoming data records are stored as received, preserving their original state. |
| 2 | Versioned Data Records | Implement versioning for data records, allowing updates while maintaining a history of changes. |
| 3 | Hybrid Approach | Combine immutable storage for critical data with versioned records for less critical data, balancing performance and integrity. |

### Decision

**We will** implement an immutable data store for all incoming source records to ensure data integrity and provenance.

**Because** this approach guarantees that all data is preserved in its original state, allowing for full traceability and compliance with regulatory requirements.

**This means** that all data points displayed in the FDSS will carry complete provenance metadata, and conflicting records will be visible for operator review.

### Consequences

**Benefits:**

- Ensures full traceability of data, enhancing compliance with safety and environmental regulations.
- Prevents data loss or corruption, maintaining operational integrity.

**Trade-offs:**

- Increased storage requirements due to the immutability of records.
- Potential performance overhead when querying large datasets.

**Risks:**

- Data retrieval performance may degrade with high volumes of immutable records → Mitigation: Implement indexing strategies to optimize query performance.

**Obligations:**

- The data engineering team must ensure that all incoming data adheres to the immutability requirement and that provenance metadata is captured.

---

## ADR-FDSS-02: Cross-Domain Evidence Correlation

| Field | Value |
|---|---|
| **ADR ID** | ADR-FDSS-02 |
| **Status** | Proposed |
| **Date** | 2026-07-15 |
| **Owner** | Lead Product Manager |
| **Stakeholders** | Fleet Operations Team, Data Engineering Team |
| **System** | Fleet Decision Support System (FDSS) |
| **Domain** | Fleet Operations |
| **Priority** | Critical |
| **Related** | ADR-FDSS-01, ADR-FDSS-03 |

### Context

The FDSS must correlate evidence across multiple domains to surface compound exposures that no single domain would identify in isolation. This requires a robust correlation engine that can analyze data from various sources, such as telemetry, maintenance records, and port notices. The system must provide clear visibility into how different signals interact and contribute to operational risks. The need for timely and accurate decision-making drives the requirement for effective cross-domain evidence correlation.

### Options Evaluated

| # | Option | Description |
|---|---|---|
| 1 | Rule-Based Correlation Engine | Implement a rule-based engine that applies predefined rules to correlate evidence across domains. |
| 2 | Machine Learning Correlation | Use machine learning algorithms to identify patterns and correlations in the data dynamically. |
| 3 | Hybrid Correlation Approach | Combine rule-based logic with machine learning to leverage the strengths of both methods. |

### Decision

**We will** implement a hybrid correlation approach that combines rule-based logic with machine learning algorithms.

**Because** this allows for both predefined rules to ensure compliance and dynamic learning to adapt to new patterns in the data.

**This means** the system will be able to surface compound exposures effectively while maintaining regulatory compliance.

### Consequences

**Benefits:**

- Enhances the ability to identify complex operational risks through dynamic learning.
- Ensures compliance with safety and environmental regulations through rule-based checks.

**Trade-offs:**

- Increased complexity in the correlation engine may require more extensive testing and validation.
- Potential for overfitting in machine learning models if not properly managed.

**Risks:**

- Misidentification of compound exposures due to incorrect rule definitions → Mitigation: Regularly review and update correlation rules based on operational feedback.

**Obligations:**

- The data engineering team must maintain and update the correlation rules and machine learning models to ensure accuracy and relevance.

---

## ADR-FDSS-03: Advisory-Only System Architecture

| Field | Value |
|---|---|
| **ADR ID** | ADR-FDSS-03 |
| **Status** | Proposed |
| **Date** | 2026-07-15 |
| **Owner** | Lead Product Manager |
| **Stakeholders** | Fleet Operations Team, Compliance Team |
| **System** | Fleet Decision Support System (FDSS) |
| **Domain** | Fleet Operations |
| **Priority** | Critical |
| **Related** | ADR-FDSS-01, ADR-FDSS-02 |

### Context

The FDSS is designed to be an advisory-only system, meaning it will not execute any operational commands or make decisions on behalf of the crew. This architecture is crucial to maintain the authority of onboard personnel and comply with regulatory requirements. The system must present information and options to support human decision-making without overriding or replacing human authority. This decision is driven by the need to ensure safety and compliance while providing valuable insights to operators.

### Options Evaluated

| # | Option | Description |
|---|---|---|
| 1 | Fully Autonomous System | Develop a system that can autonomously make decisions based on data inputs. |
| 2 | Advisory-Only System | Design the system to provide recommendations and insights without executing commands. |
| 3 | Semi-Autonomous System | Create a system that can execute certain commands but requires human approval for critical decisions. |

### Decision

**We will** design the FDSS as an advisory-only system.

**Because** this approach ensures that human operators retain ultimate authority over vessel operations, aligning with safety and regulatory requirements.

**This means** the system will provide insights and recommendations, but all operational decisions will remain with the crew.

### Consequences

**Benefits:**

- Maintains compliance with regulatory requirements regarding human authority.
- Reduces the risk of operational errors due to automated decision-making.

**Trade-offs:**

- May limit the speed of decision-making in high-pressure situations where automated responses could be beneficial.
- Requires robust training and support for operators to effectively utilize the advisory insights.

**Risks:**

- Operators may become overly reliant on the system's recommendations → Mitigation: Provide comprehensive training on the importance of human oversight.

**Obligations:**

- The product team must ensure that all system features and user interfaces reinforce the advisory nature of the system.

---

## ADR-FDSS-04: Offline Functionality and Degraded Connectivity

| Field | Value |
|---|---|
| **ADR ID** | ADR-FDSS-04 |
| **Status** | Proposed |
| **Date** | 2026-07-15 |
| **Owner** | Lead Product Manager |
| **Stakeholders** | Fleet Operations Team, IT-OT Team |
| **System** | Fleet Decision Support System (FDSS) |
| **Domain** | Fleet Operations |
| **Priority** | High |
| **Related** | ADR-FDSS-01, ADR-FDSS-02 |

### Context

The FDSS must operate effectively even under degraded connectivity conditions, as vessel-to-shore communication can be unreliable. Core read functions and decision-recording capabilities must remain available offline to ensure that operators can continue to make informed decisions without interruption. This requirement is driven by the need for operational continuity and the safety of vessel operations.

### Options Evaluated

| # | Option | Description |
|---|---|---|
| 1 | Full Offline Capability | Enable the entire system to function offline with all features available. |
| 2 | Limited Offline Capability | Allow only core read functions to operate offline, with decision recording disabled. |
| 3 | Queued Decision Recording | Implement a system that allows decision recording during offline periods, with synchronization upon reconnection. |

### Decision

**We will** implement queued decision recording to allow operators to record decisions during offline periods.

**Because** this ensures that no critical decisions are lost during connectivity interruptions, while still allowing for core read functions to operate offline.

**This means** that operators can continue to make informed decisions and record their rationale, which will be synchronized once connectivity is restored.

### Consequences

**Benefits:**

- Enhances operational continuity during connectivity issues, ensuring that decision-making is not interrupted.
- Provides a complete audit trail of decisions made during offline periods.

**Trade-offs:**

- Increased complexity in managing offline data synchronization and potential for data conflicts.
- Requires robust error handling to manage synchronization failures.

**Risks:**

- Decision records may be lost if synchronization fails → Mitigation: Implement a robust queuing and retry mechanism for decision records.

**Obligations:**

- The IT-OT team must ensure that the offline functionality is thoroughly tested and that synchronization processes are reliable.

---

## ADR-FDSS-05: User Interface and Usability

| Field | Value |
|---|---|
| **ADR ID** | ADR-FDSS-05 |
| **Status** | Proposed |
| **Date** | 2026-07-15 |
| **Owner** | Lead Product Manager |
| **Stakeholders** | Fleet Operations Team, UX/UI Team |
| **System** | Fleet Decision Support System (FDSS) |
| **Domain** | Fleet Operations |
| **Priority** | High |
| **Related** | ADR-FDSS-01, ADR-FDSS-02 |

### Context

The FDSS must provide a user-friendly interface that allows operators to navigate seamlessly between the fleet overview, vessel evidence, and decision recording. Given the complexity of the data and the need for quick access to critical information, usability is a top priority. The system must be designed to minimize cognitive load and ensure that operators can easily find and interpret the information they need.

### Options Evaluated

| # | Option | Description |
|---|---|---|
| 1 | Complex Interface | Develop a feature-rich interface with extensive options and configurations. |
| 2 | Simplified Interface | Create a streamlined interface focused on essential features and ease of use. |
| 3 | Adaptive Interface | Implement an interface that adapts based on user roles and preferences, providing relevant features dynamically. |

### Decision

**We will** develop a simplified interface focused on essential features and ease of use.

**Because** this approach minimizes cognitive load and allows operators to quickly access critical information without unnecessary complexity.

**This means** that the system will prioritize usability, ensuring that operators can navigate efficiently and make informed decisions.

### Consequences

**Benefits:**

- Enhances operator efficiency and reduces training time.
- Improves decision-making speed by providing quick access to relevant information.

**Trade-offs:**

- May limit advanced features that could be beneficial for power users.
- Requires careful consideration of which features to include in the simplified interface.

**Risks:**

- Important features may be overlooked in the simplification process → Mitigation: Conduct user testing to validate feature selection and usability.

**Obligations:**

- The UX/UI team must engage with operators during the design process to ensure that the interface meets their needs and expectations.
