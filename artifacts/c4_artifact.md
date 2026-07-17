# C4 Architecture Document

## C4 Level 1 — Context Diagram

### C4 Level 1 (System Context) for MarisNova Fleet Decision Support System (FDSS)

### Users/Actors

The following users and actors interact with the Fleet Decision Support System (FDSS):

| User/Actor | Role Description |
|---|---|
| **Fleet Operations Director** | Executive sponsor overseeing fleet operations and decision-making. |
| **Marine Superintendent** | Primary operator responsible for voyage execution, port constraints, and supporting vessel Masters. |
| **Technical Superintendent** | Primary operator focused on machinery trends, maintenance status, and vendor coordination. |
| **Designated Person Ashore (DPA)** | Safety gatekeeper ensuring timely safety management escalation with an evidence trail. |
| **Crewing Manager** | Domain operator managing crew availability, qualifications, and fatigue exposure. |
| **Chartering and Commercial Operations** | Domain operator focused on ETA, berth, cargo performance, and early delay warnings. |
| **Cargo and Reefer Control** | Domain operator managing container, reefer, and dangerous-goods exceptions against vessel plans. |
| **Environmental Compliance Manager** | Regulatory role ensuring compliance with environmental regulations and reporting. |
| **Procurement and Bunker Manager** | Domain operator overseeing fuel quantity, quality, and delivery reconciliations. |
| **Port Agents and Terminals** | External data providers supplying port-related advisories and updates. |
| **Masters and Chief Engineers** | Shipboard authorities responsible for vessel operations and decision-making. |
| **Cybersecurity / IT-OT Team** | Risk and security personnel monitoring cybersecurity events and data integrity. |
| **Vessel Owners** | Commercial principals with interests in operational decisions and notifications. |
| **Insurers, Class, Flag Administrations** | Regulatory principals requiring assurance records and notifications related to compliance. |
| **FOC Duty Operator** | Marine/Technical Operations Duty Operator monitoring fleet operations and responding to alerts. |
| **Data Analysts** | Users analyzing data for insights and operational improvements. |
| **Platform Operators** | Technical personnel managing the FDSS infrastructure and ensuring system availability. |
| **Auditors** | External or internal auditors reviewing compliance and operational decisions. |

### External Systems

The FDSS interacts with various external systems to gather data and provide insights. The following external systems are identified:

| External System | Description |
|---|---|
| **Identity & Access Management** | System managing user authentication and authorization for secure access to FDSS. |
| **Position and Movement Systems** | Systems providing real-time vessel position data (e.g., AIS feeds). |
| **Voyage Management Systems** | Systems managing voyage plans, port calls, and charter obligations. |
| **Vessel Registry** | Central repository of vessel identities and attributes. |
| **Noon Reports** | Systems providing daily operational reports from vessels. |
| **Engine Telemetry Systems** | Systems collecting and reporting engine performance and status data. |
| **Maintenance Management Systems** | Systems tracking planned maintenance and work orders for vessels. |
| **Crew Management Systems** | Systems managing crew assignments, qualifications, and hours of rest. |
| **Bunker Management Systems** | Systems overseeing fuel delivery, quality, and inventory management. |
| **Environmental Compliance Systems** | Systems ensuring compliance with environmental regulations (e.g., MARPOL). |
| **Port Notices and Agent Messaging** | Systems providing updates and advisories from port agents and terminals. |
| **Cybersecurity Monitoring Systems** | Systems tracking cybersecurity events and potential threats. |
| **Weather Forecasting Systems** | Systems providing weather data and forecasts affecting vessel operations. |
| **Data Warehouse / Lakehouse** | Centralized data storage for historical analysis and reporting. |
| **Rules Engine** | System applying business rules for decision-making and alert generation. |
| **Workflow Engine** | System managing operational workflows and task assignments. |
| **Audit Store** | System storing decision records and audit trails for compliance. |
| **Observability Platform** | System monitoring the health and performance of the FDSS and its components. |

### Relationships

The FDSS serves as a central hub for the Fleet Operations Centre (FOC), aggregating data from various external systems and providing a unified view for users. The relationships between users and external systems can be summarized as follows:

- Users interact with the FDSS to access real-time data, make informed decisions, and record their actions.
- External Systems feed data into the FDSS, enabling it to correlate evidence across domains and present actionable insights to users.
- The FDSS ensures that all interactions are governed by strict authority boundaries, maintaining an advisory-only stance without executing operational commands.

This context diagram illustrates the interconnectedness of users and external systems, highlighting the FDSS's role in facilitating informed decision-making within the Fleet Operations Centre.

---

## C4 Level 2 — Container Diagram

### C4 Level 2 (Containers) for MarisNova Fleet Decision Support System (FDSS)

### Overview

The C4 Level 2 diagram provides a detailed view of the containers within the Fleet Decision Support System (FDSS). Each container represents a significant component of the system, outlining its responsibilities, technologies used, and interactions with other containers and external systems.

### Containers

#### 1. User Interface (UI)

**Responsibilities:**

- Provides a web-based interface for Fleet Operations Centre (FOC) operators to interact with the FDSS.
- Displays fleet overview, vessel details, evidence correlation, and decision recording features.

**Technologies:**

- React.js or Angular for front-end development.
- HTML/CSS for layout and styling.

**Interactions:**

- Communicates with the API Gateway to fetch and display data.
- Sends user actions (e.g., decision records) to the API Gateway.

#### 2. API Gateway

**Responsibilities:**

- Acts as a single entry point for all client requests.
- Routes requests to appropriate backend services and aggregates responses.
- Handles authentication and authorization.

**Technologies:**

- Node.js or Spring Boot for API development.
- JSON Web Tokens (JWT) for secure access.

**Interactions:**

- Receives requests from the User Interface.
- Interacts with the Identity & Risk Service for user authentication.
- Routes requests to various backend services (e.g., Evidence Correlation Service, Decision Recording Service).

#### 3. Identity & Risk Service

**Responsibilities:**

- Manages user identities and access control.
- Evaluates risk profiles for decision-making.

**Technologies:**

- Java or Python for service implementation.
- PostgreSQL or MongoDB for user data storage.

**Interactions:**

- Communicates with the API Gateway for user authentication.
- Provides user roles and permissions to other services.

#### 4. Evidence Correlation Service

**Responsibilities:**

- Aggregates and correlates data from multiple source systems.
- Identifies compound exposures and prioritizes vessel concerns.

**Technologies:**

- Apache Kafka for real-time data streaming.
- Apache Spark for data processing and correlation.

**Interactions:**

- Receives data from various source systems (e.g., AIS, telemetry).
- Sends correlated evidence to the API Gateway for display in the UI.

#### 5. Decision Recording Service

**Responsibilities:**

- Records decisions made by operators, including rationale and evidence references.
- Maintains an immutable audit trail of all decisions.

**Technologies:**

- Node.js or Python for service implementation.
- NoSQL database (e.g., MongoDB) for storing decision records.

**Interactions:**

- Receives decision records from the API Gateway.
- Provides audit logs to the UI for review.

#### 6. Data Ingestion Service

**Responsibilities:**

- Ingests data from various source systems into the FDSS.
- Ensures data quality and integrity during ingestion.

**Technologies:**

- Apache NiFi or custom ETL scripts for data ingestion.
- PostgreSQL or a data lake for storage.

**Interactions:**

- Pulls data from source systems (e.g., AIS, maintenance systems).
- Sends ingested data to the Evidence Correlation Service for processing.

#### 7. Audit and Compliance Service

**Responsibilities:**

- Monitors and logs all actions taken within the FDSS.
- Ensures compliance with regulatory and internal standards.

**Technologies:**

- ELK Stack (Elasticsearch, Logstash, Kibana) for logging and monitoring.

**Interactions:**

- Receives logs from all services (API Gateway, Decision Recording Service).
- Provides compliance reports to authorized users.

#### 8. External Systems

**Responsibilities:**

- Provide data to the FDSS from various operational domains.

**Technologies:**

- Various (e.g., AIS, telemetry systems, maintenance systems).

**Interactions:**

- Data is ingested by the Data Ingestion Service.
- Provides real-time updates to the Evidence Correlation Service.

### Container Interaction Summary

| Container | Interacts With | Description |
|---|---|---|
| User Interface | API Gateway | Sends requests and receives data for display. |
| API Gateway | Identity & Risk Service | Authenticates user requests. |
| API Gateway | Evidence Correlation Service | Routes requests for correlated evidence. |
| API Gateway | Decision Recording Service | Sends decision records for storage. |
| Identity & Risk Service | API Gateway | Provides user roles and permissions. |
| Evidence Correlation Service | Data Ingestion Service | Receives ingested data for correlation. |
| Decision Recording Service | API Gateway | Receives decision records from the UI. |
| Audit and Compliance Service | All Services | Collects logs and compliance data from all services. |
| External Systems | Data Ingestion Service | Supplies operational data for ingestion. |

---

## C4 Level 3 — Component Diagram

### C4 Level 3 (Component) Diagrams for MarisNova Fleet Decision Support System (FDSS)

In this section, we will detail the internal components of each major container identified in the C4 Level 2 (Containers) diagram for the MarisNova Fleet Decision Support System (FDSS). Each component will be described along with its responsibilities and interactions with other components.

### 1. Experience & Control Plane

#### 1.1 Portal/API

**Responsibilities:**

- Serves as the primary interface for users to interact with the FDSS.
- Handles user authentication and authorization.
- Routes requests to appropriate backend services.
- Provides RESTful API endpoints for external integrations.

#### 1.2 Identity & Risk Service

**Responsibilities:**

- Manages user identities and roles.
- Enforces access control based on user roles.
- Evaluates risk profiles for actions taken within the system.
- Provides identity resolution for vessels and voyages.

#### 1.3 AI Gateway

**Responsibilities:**

- Acts as a mediator between the user interface and AI-driven components.
- Routes requests for evidence correlation and decision support.
- Manages AI model interactions and responses.

#### 1.4 Task Router

**Responsibilities:**

- Directs incoming requests to the appropriate processing components.
- Balances load across multiple processing units.
- Monitors task completion and error handling.

#### 1.5 Prompt Compiler

**Responsibilities:**

- Compiles user requests into structured prompts for AI models.
- Ensures prompts are contextually relevant and formatted correctly.
- Manages prompt templates and versioning.

#### 1.6 Context Orchestrator

**Responsibilities:**

- Maintains the context of user sessions and interactions.
- Tracks user navigation and state across the application.
- Provides contextual information to other components as needed.

---

### 2. Knowledge & Action Plane

#### 2.1 RAG Platform (Retrieval-Augmented Generation)

**Responsibilities:**

- Integrates retrieval mechanisms with generative models.
- Enhances AI responses with real-time data from multiple sources.
- Manages the lifecycle of retrieval and generation processes.

#### 2.2 RAG Ingestion

**Responsibilities:**

- Ingests data from various source systems into the RAG platform.
- Normalizes and transforms data for consistency.
- Maintains data provenance and integrity during ingestion.

#### 2.3 GraphRAG

**Responsibilities:**

- Utilizes graph-based models to enhance data retrieval.
- Correlates multi-domain evidence to identify compound exposures.
- Supports complex queries across interconnected data points.

#### 2.4 SQL RAG

**Responsibilities:**

- Executes SQL queries against structured data sources.
- Provides results to the RAG platform for further processing.
- Ensures data consistency and integrity during retrieval.

#### 2.5 Tool Gateway

**Responsibilities:**

- Manages access to external tools and services.
- Facilitates integration with third-party APIs and data sources.
- Ensures secure and efficient communication with external systems.

#### 2.6 Rules Service

**Responsibilities:**

- Implements business rules for decision-making processes.
- Evaluates conditions and triggers actions based on defined rules.
- Provides a rule engine for dynamic rule management.

#### 2.7 Human Approval Service

**Responsibilities:**

- Manages workflows for human decision-making and approvals.
- Tracks approval statuses and maintains audit trails.
- Notifies relevant stakeholders of pending approvals.

#### 2.8 Agent Runtime

**Responsibilities:**

- Executes agent-based tasks and workflows.
- Manages the lifecycle of autonomous agents within the system.
- Coordinates interactions between agents and human operators.

#### 2.9 Sandbox

**Responsibilities:**

- Provides a safe environment for testing and experimentation.
- Allows operators to simulate scenarios without impacting production.
- Facilitates training and validation of new features.

---

### 3. Model & Assurance Plane

#### 3.1 Model Router

**Responsibilities:**

- Directs requests to the appropriate AI models based on context.
- Manages model versioning and updates.
- Ensures optimal model selection for specific tasks.

#### 3.2 LLM Runtime (Large Language Model)

**Responsibilities:**

- Executes large language models for natural language processing tasks.
- Handles inference requests and manages model performance.
- Provides responses based on user queries and contextual data.

#### 3.3 Validation

**Responsibilities:**

- Validates incoming data against defined schemas and rules.
- Ensures data quality and integrity before processing.
- Flags discrepancies and alerts relevant stakeholders.

#### 3.4 Evaluation

**Responsibilities:**

- Assesses the performance of AI models and decision-making processes.
- Provides feedback loops for continuous improvement.
- Tracks metrics and success criteria for model evaluation.

#### 3.5 Observability & FinOps

**Responsibilities:**

- Monitors system performance and resource utilization.
- Provides insights into operational costs and efficiency.
- Tracks anomalies and alerts operators to potential issues.

#### 3.6 Audit Store

**Responsibilities:**

- Maintains a comprehensive audit trail of all actions and decisions.
- Ensures compliance with regulatory and operational standards.
- Provides access to historical data for review and analysis.

#### 3.7 Registries

**Responsibilities:**

- Manages registries for vessels, voyages, and operational data.
- Ensures data consistency and accessibility across the system.
- Facilitates identity resolution and data correlation.

---

## C4 Level 4 — Code-Level Contracts

### 1. Data Models

#### 1.1 Vessel

```json
{
  "Vessel": {
    "id": "string",
    "name": "string",
    "type": "string",
    "registry": "string",
    "aliases": ["string"],
    "status": "string",
    "lastReported": "timestamp",
    "provenance": {
      "source": "string",
      "sourceId": "string",
      "eventTime": "timestamp",
      "reportTime": "timestamp",
      "receiptTime": "timestamp"
    }
  }
}
```

#### 1.2 Decision Record

```json
{
  "DecisionRecord": {
    "id": "string",
    "conditionId": "string",
    "decisionText": "string",
    "decisionType": "string",
    "evidenceReferences": ["string"],
    "authorityRole": "string",
    "operatorId": "string",
    "timestamp": "timestamp"
  }
}
```

#### 1.3 Evidence

```json
{
  "Evidence": {
    "id": "string",
    "type": "string",
    "value": "string",
    "vesselId": "string",
    "timestamp": "timestamp",
    "provenance": {
      "source": "string",
      "sourceId": "string",
      "eventTime": "timestamp",
      "reportTime": "timestamp",
      "receiptTime": "timestamp"
    },
    "status": "string"
  }
}
```

### 2. Interfaces

#### 2.1 API Endpoints

##### 2.1.1 Get Vessel Overview

**Endpoint:** `GET /api/vessels`

**Response:**

```json
{
  "vessels": [
    {
      "id": "string",
      "name": "string",
      "type": "string",
      "status": "string",
      "attentionIndicator": "number",
      "evidence": [
        {
          "id": "string",
          "type": "string",
          "value": "string",
          "timestamp": "timestamp"
        }
      ]
    }
  ]
}
```

##### 2.1.2 Record Decision

**Endpoint:** `POST /api/decisions`

**Request Body:**

```json
{
  "conditionId": "string",
  "decisionText": "string",
  "decisionType": "string",
  "evidenceReferences": ["string"],
  "authorityRole": "string",
  "operatorId": "string"
}
```

**Response:**

```json
{
  "id": "string",
  "timestamp": "timestamp"
}
```

##### 2.1.3 Get Vessel Evidence

**Endpoint:** `GET /api/vessels/{vesselId}/evidence`

**Response:**

```json
{
  "evidence": [
    {
      "id": "string",
      "type": "string",
      "value": "string",
      "timestamp": "timestamp",
      "provenance": {
        "source": "string",
        "sourceId": "string",
        "eventTime": "timestamp",
        "reportTime": "timestamp",
        "receiptTime": "timestamp"
      },
      "status": "string"
    }
  ]
}
```

### 3. API Contracts

#### 3.1 Error Handling

All API responses should include an error object in case of failure:

```json
{
  "error": {
    "code": "string",
    "message": "string",
    "details": "string"
  }
}
```

#### 3.2 Authentication

All API endpoints require authentication via a Bearer token in the Authorization header:

```
Authorization: Bearer {token}
```

### 4. Summary

The above code-level contracts define the essential data models, interfaces, and API contracts for the Fleet Decision Support System (FDSS). These contracts ensure that the system adheres to the principles of advisory-only operations, maintains evidence integrity, and provides a clear structure for data handling and decision recording.
