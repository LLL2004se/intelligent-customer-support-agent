\# System Architecture



\## Intelligent Customer Support \& Operations Agent



\## 1. Overview



The Intelligent Customer Support \& Operations Agent is a stateful AI-powered customer support system designed for a fictional e-commerce business.



The application provides three primary workflows:



\- Order status inquiries

\- Order cancellation requests

\- Refund requests



It combines a FastAPI backend, an SQLite database, an agent orchestration layer, deterministic business policies, typed tools, and human-in-the-loop approval workflows.



The system is designed to ensure that AI-assisted decisions do not bypass application-level business rules or authorization checks.



\## 2. Architecture Goals



The architecture focuses on the following engineering goals:



1\. \*\*Modularity:\*\* Separate API handling, agent logic, business policies, database operations, and tool execution.

2\. \*\*Deterministic policy enforcement:\*\* Enforce business rules in application code rather than relying on LLM-generated decisions.

3\. \*\*Human oversight:\*\* Require administrator approval before executing sensitive mock write operations.

4\. \*\*State management:\*\* Maintain conversation history and action-request records.

5\. \*\*Security:\*\* Enforce customer order ownership checks and administrator authentication.

6\. \*\*Auditability:\*\* Record important customer and administrator actions.

7\. \*\*Resilience:\*\* Support deterministic fallback behavior when an external LLM API is unavailable.



\## 3. High-Level System Components



The system consists of these major components:



\- \*\*API Layer:\*\* Exposes HTTP endpoints using FastAPI.

\- \*\*Agent Layer:\*\* Interprets customer messages and coordinates support workflows.

\- \*\*LLM Integration:\*\* Optional Groq integration for AI-assisted intent classification and tool planning.

\- \*\*Tool Layer:\*\* Provides typed operations for order lookup, eligibility checks, and action requests.

\- \*\*Policy Engine:\*\* Enforces cancellation and refund eligibility rules.

\- \*\*Approval Layer:\*\* Manages administrator review and approval decisions.

\- \*\*Persistence Layer:\*\* Stores customers


## 4. Component-Level Architecture

### 4.1 API Layer — FastAPI

The API layer receives customer and administrator requests and exposes the application's functionality through REST endpoints.

Responsibilities:

- Validate incoming request data.
- Route requests to the appropriate application services.
- Apply administrator authentication dependencies.
- Return structured JSON responses.
- Expose interactive API documentation through Swagger UI.

### 4.2 Agent Layer

The agent coordinates customer support interactions.

Responsibilities:

- Detect customer intent.
- Identify relevant order references.
- Select the appropriate support workflow.
- Invoke application tools.
- Generate customer-facing responses.
- Maintain conversation context.

The agent supports deterministic fallback behavior when optional LLM integration is unavailable.

### 4.3 Optional LLM Integration

Groq provides optional AI-assisted intent classification and tool planning.

The LLM is not the authority for business policy decisions.

Application-level validation remains responsible for enforcing eligibility, ownership, and approval requirements.

### 4.4 Tool Layer

The tool layer exposes structured operations used by the agent.

Core operations include:

- `lookup_order`: Retrieve order information.
- `check_eligibility`: Evaluate cancellation or refund eligibility.
- `create_action_request`: Create a request for administrator approval.

These operations separate agent orchestration from business operations.

### 4.5 Policy Engine

The policy engine contains deterministic business rules.

Examples:

- Cancellation eligibility based on order status.
- Refund eligibility based on delivery status and delivery date.
- Additional review for refunds above the configured threshold.
- Customer ownership validation.

Policies are enforced by Python application code.

### 4.6 Approval Layer

The approval layer manages sensitive write operations.

Workflow:

1. Customer submits a cancellation or refund request.
2. The system validates the request.
3. An eligible request enters the pending approval queue.
4. An administrator approves or rejects the request.
5. The application updates the corresponding order state when approved.
6. The decision is recorded in the audit log.

### 4.7 Persistence Layer

SQLite provides the application's demonstration database.

It stores:

- Synthetic customers
- Orders
- Conversations
- Conversation messages
- Action requests and approvals
- Audit events

Database access is handled through the application's repository and database modules.

## 5. Request Lifecycle

### 5.1 Order Status Workflow

1. Customer submits an order inquiry through `POST /chat`.
2. FastAPI validates the request.
3. The agent identifies the order-status intent.
4. The agent invokes the order lookup tool.
5. The application verifies customer ownership.
6. The repository retrieves the order from SQLite.
7. The agent prepares a response.
8. The conversation and interaction details are persisted.
9. The API returns the response to the customer.

### 5.2 Cancellation Workflow

1. Customer submits a cancellation request.
2. The agent identifies the cancellation intent.
3. The order lookup tool retrieves the relevant order.
4. The policy engine evaluates cancellation eligibility.
5. If eligible, an action request is created.
6. The request enters the pending approval queue.
7. An administrator reviews the request.
8. The administrator approves or rejects it.
9. If approved, the application updates the order status.
10. The decision and related actions are recorded in the audit log.

### 5.3 Refund Workflow

1. Customer submits a refund request.
2. The agent identifies the refund intent.
3. The system retrieves the relevant order.
4. The policy engine checks delivery status, delivery date, and refund threshold.
5. Eligible requests enter the approval queue.
6. An administrator reviews the request.
7. The administrator approves or rejects it.
8. An approved request updates the simulated order state.
9. The application records the decision in the audit log.

Refund approval is simulated and does not initiate an actual financial transaction.

## 6. Request Sequence Diagram

```mermaid
sequenceDiagram
    actor Customer
    participant API as FastAPI
    participant Agent as Support Agent
    participant Policy as Policy Engine
    participant Tools as Typed Tools
    participant DB as SQLite
    actor Admin

    Customer->>API: Submit support request
    API->>Agent: Process message
    Agent->>Tools: Invoke appropriate tool
    Tools->>Policy: Validate eligibility and ownership
    Policy-->>Tools: Validation result

    alt Read-only order inquiry
        Tools->>DB: Retrieve order
        DB-->>Tools: Order information
        Tools-->>Agent: Tool result
        Agent-->>API: Customer response
        API-->>Customer: JSON response
    else Cancellation or refund request
        Tools->>DB: Create action request
        DB-->>Tools: Pending approval
        Tools-->>Agent: Request created
        Agent-->>API: Approval pending response
        API-->>Customer: Request confirmation
        Admin->>API: Approve or reject
        API->>DB: Record decision and update state
        DB-->>API: Updated result
        API-->>Admin: Decision confirmation
    end
```

## 7. Database Design

The application uses SQLite to persist synthetic business and interaction data.

### 7.1 Core Data Entities

| Entity | Responsibility |
|---|---|
| Customers | Stores synthetic customer records |
| Orders | Stores customer orders and their current status |
| Conversations | Maintains conversation-level state |
| Messages | Stores individual conversation messages |
| Action Requests | Tracks cancellation and refund requests |
| Audit Events | Records important system and administrative actions |

### 7.2 Data Relationships

- A customer can have multiple orders.
- A customer can participate in multiple conversations.
- A conversation can contain multiple messages.
- An order can be associated with action requests.
- Approval decisions and important operations generate audit events.

The database repository layer is responsible for accessing and updating persisted records.

## 8. Security Architecture

### 8.1 Customer Ownership Checks

Customer-facing order operations verify that the requested order belongs to the supplied customer identifier.

Unauthorized order access is rejected.

Customer identifiers are not equivalent to authenticated customer identities. Production deployment requires a proper authentication mechanism.

### 8.2 Administrator Authentication

Administrative endpoints use API-key authentication through the `X-Admin-Key` HTTP header.

The administrator key is configured through the `ADMIN_API_KEY` environment variable.

Secrets must not be committed to source control.

### ### 8.3 Human Approval

Cancellation and refund requests that require approval are not executed immediately. They create pending action requests that must be reviewed by an authorized administrator.

The administrator can approve or reject a pending request through the protected approval endpoints. The system records the decision and updates the corresponding order state when appropriate.

### 8.4 Demo Reset Protection

The demo reset functionality is disabled by default through the `ENABLE_DEMO_RESET` configuration setting. If enabled, the reset endpoint also requires administrator authorization.

### 9. Deployment Architecture

The application is containerized using Docker and deployed as a web service on Render.

Deployment components:

- **Source control:** GitHub repository.
- **Containerization:** Docker.
- **Hosting:** Render.
- **Application server:** Uvicorn running the FastAPI application.
- **Database:** SQLite.

Important application endpoints:

- `/health` — service health check.
- `/docs` — interactive Swagger API documentation.
- `/openapi.json` — OpenAPI specification.

Live deployment:

- Application: https://intelligent-customer-support-agent-01yp.onrender.com
- API documentation: https://intelligent-customer-support-agent-01yp.onrender.com/docs

**Database deployment consideration:** The current Render Free deployment uses SQLite. Its local filesystem is ephemeral, so database contents may not survive service restarts or redeployments. PostgreSQL or another managed database is recommended for persistent production data.

### 10. Reliability and Failure Handling

The application includes several mechanisms to improve reliability:

- Deterministic fallback behavior when the optional LLM is unavailable.
- Business policies enforced independently of LLM-generated responses.
- Customer ownership validation before accessing order information.
- Idempotency protections for supported action requests.
- Human approval before controlled operations are finalized.
- Audit events for important operations and decisions.
- Automated tests covering API behavior, policies, and security checks.

These mechanisms help make the system predictable and easier to troubleshoot.

### 11. Known Limitations and Future Improvements

**Current limitations**

- Customer identifiers are used for ownership checks but do not provide full customer authentication.
- SQLite is suitable for the demonstration but not the preferred choice for scalable production deployment.
- Refunds are simulated; no actual payment gateway is connected.
- No real shipping provider or order management platform is integrated.
- LLM integration is optional and depends on external API availability.

**Future improvements**

- Add customer authentication using OAuth2 or JWT.
- Migrate persistent storage to PostgreSQL.
- Integrate real payment and shipping providers.
- Introduce role-based access control with more granular permissions.
- Add monitoring, metrics, and centralized logging.
- Expand evaluation with larger and more diverse test datasets.

### 12. Conclusion

The Intelligent Customer Support & Operations Agent demonstrates how AI-assisted customer support workflows can be combined with deterministic business policies, typed tools, human approval, persistent application state, and audit logging.

The architecture emphasizes controlled automation rather than allowing an LLM to independently perform sensitive business operations.

---

## 13. Visual System Architecture

The following diagram illustrates the main components and interactions within the application.

```mermaid
flowchart TD
    A["Customer"] --> B["FastAPI REST API"]
    B --> C["Support Agent / Orchestrator"]

    C --> D["Intent Detection & Workflow"]
    D --> E["Typed Tools"]

    C -. "Optional AI assistance" .-> F["Groq LLM"]
    F -. "Suggested response / intent" .-> C

    E --> G["Business Policy Engine"]
    G --> H["SQLite Database"]

    G --> I{"Approval required?"}
    I -- "No" --> J["Return Response"]
    I -- "Yes" --> K["Create Pending Action Request"]

    K --> H
    K --> L["Administrator Review"]
    L --> M{"Approve or Reject?"}

    M -- "Approve" --> N["Execute Permitted Action"]
    M -- "Reject" --> O["Reject Action"]

    N --> H
    O --> H

    H --> P["Audit Events"]
    J --> Q["Customer Response"]
    N --> Q
    O --> Q
</mermaid>
```

**Diagram explanation:**

- Customers interact through the FastAPI REST API.
- The support agent identifies intent and coordinates workflows.
- Typed tools access order information and business operations.
- The policy engine enforces deterministic business rules.
- Groq provides optional LLM assistance.
- Sensitive actions can require administrator approval.
- SQLite stores application state and audit information.
- The API returns the final response to the customer.