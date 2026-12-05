# Intelligent Customer Support & Operations Agent

A stateful AI-powered customer support agent for a fictional e-commerce business. Built with **FastAPI, Python, SQLite, optional Groq LLM integration, and human-in-the-loop approval workflows**.

The system handles customer order inquiries, cancellation requests, and refund requests while enforcing deterministic business policies, customer ownership checks, audit logging, and approval checkpoints.

**Live Demo:** https://intelligent-customer-support-agent-01yp.onrender.com
**API Documentation:** https://intelligent-customer-support-agent-01yp.onrender.com/docs

---

## Key Features

- **Order Status Lookup:** Retrieve order details and tracking information.
- **Cancellation Workflow:** Submit eligible cancellation requests.
- **Refund Workflow:** Validate refund eligibility before creating requests.
- **AI Agent Integration:** Optional Groq LLM integration for intent classification and tool planning.
- **Deterministic Policy Engine:** Business rules are enforced in Python rather than delegated to the LLM.
- **Human-in-the-Loop:** Sensitive write actions require administrator approval.
- **Persistent Conversations:** Store conversation messages and interaction history.
- **Customer Ownership Validation:** Prevent customers from accessing other customers' orders.
- **Idempotency Protection:** Prevent duplicate action requests.
- **Audit Logging:** Track important actions and administrative decisions.
- **REST API:** FastAPI endpoints with interactive Swagger documentation.
- **Docker Support:** Containerized deployment.
- **Automated Testing:** Pytest-based API and business-logic tests.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Backend | FastAPI |
| Database | SQLite |
| AI Integration | Groq API (optional) |
| API Documentation | Swagger / OpenAPI |
| Testing | Pytest |
| Containerization | Docker |
| Deployment | Render |
| Validation | Pydantic |

## Architecture

```text
                   Customer
                       |
                       v
                 FastAPI Layer
                       |
                       v
                Support Agent
                       |
              +--------+--------+
              |                 |
              v                 v
        Intent Detection   Optional Groq LLM
              |                 |
              +--------+--------+
                       |
                       v
                 Typed Tools
                       |
                       v
                Policy Engine
                       |
              +--------+--------+
              |                 |
              v                 v
         Order Lookup      Action Request
              |                 |
              v                 v
           SQLite DB      Approval Queue
                                |
                                v
                         Admin Decision
                                |
                                v
                          State Update
                                |
                                v
                          Audit Logging
```

The LLM can assist with interpreting requests and planning tool usage. Business policy validation and authorization checks remain enforced by application code.

## Supported Workflows

### 1. Order Status

Customers can ask questions such as:

> Where is my order ORD-0001?

The agent retrieves the order belonging to the requesting customer and returns its status, product, amount, and tracking information.

### 2. Order Cancellation

Customers can request cancellation.

- The policy engine checks order eligibility.
- Eligible requests enter the approval queue.
- An administrator approves or rejects the request.
- The order state is updated following approval.

### 3. Refund Request

Customers can request a refund.

- The system checks delivery status and refund eligibility.
- Requests above the configured threshold require manual review.
- Eligible requests enter the approval queue.
- An administrator makes the final decision.

**Note:** Refund processing is simulated. No actual payment or financial transaction takes place.

## API Endpoints

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| GET | `/health` | Health check | Public |
| POST | `/chat` | Customer interaction | Customer |
| GET | `/orders/{order_id}?customer_id=CUST-0001` | Retrieve customer order | Customer |
| GET | `/conversations/{conversation_id}?customer_id=CUST-0001` | Retrieve conversation | Customer |
| GET | `/approvals?status=pending` | View pending approvals | Admin |
| POST | `/approvals/{approval_id}/decision` | Approve or reject a request | Admin |
| GET | `/audit?limit=100` | Retrieve audit events | Admin |
| POST | `/demo/reset` | Reset synthetic demo data (disabled by default) | Admin |

### Authentication

Administrative endpoints require the `X-Admin-Key` HTTP header.

Example:

```http
X-Admin-Key: YOUR_ADMIN_API_KEY
```

Customer endpoints use customer identifiers and ownership checks. These identifiers are not a replacement for production-grade customer authentication.

The demo reset endpoint requires `ENABLE_DEMO_RESET=true` and valid administrator authentication.
## Example API Request

**POST `/chat`**

```json
{
  "customer_id": "CUST-0001",
  "conversation_id": "demo-1",
  "message": "Where is my order ORD-0001?"
}
```

## Business Policies

- Cancellation is permitted only when an order is in `processing` status.
- Refunds require a delivered order within the configured 30-day eligibility window.
- Refunds above $200 require manual review.
- Customers can access only their own orders.
- Write actions require administrator approval.
- Duplicate idempotency keys cannot create duplicate requests.
- Approval decisions are recorded in the audit log.

These are fictional demonstration policies, not real-world commerce policies.

## Local Installation

### Requirements

- Python 3.13 (tested development environment)
- Git
- Optional: Docker
- Optional: Groq API key

### Windows PowerShell

```powershell
git clone https://github.com/LLL2004se/intelligent-customer-support-agent.git

cd intelligent-customer-support-agent

py -3.13 -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

pip install -r requirements.txt

Copy-Item .env.example .env

uvicorn app.main:app --reload
```

Open:

http://127.0.0.1:8000/docs

The application initializes synthetic demo data on startup.

## Environment Configuration

Configure environment variables in `.env`.

| Variable | Purpose |
|---|---|
| `APP_NAME` | Application name |
| `DATABASE_PATH` | SQLite database location |
| `ADMIN_API_KEY` | Administrator API authentication |
| `GROQ_API_KEY` | Optional Groq API key |
| `GROQ_MODEL` | Groq model selection |
| `ENABLE_DEMO_RESET` | Enable or disable demo reset |

The deterministic fallback works without a Groq API key.

**Security:** Never commit `.env`, API keys, or other secrets to GitHub.

## Running Tests

```powershell
python -m pytest -v
```

Run the synthetic evaluation:

```powershell
python -m scripts.evaluate
```

The evaluation script checks representative demonstration scenarios. Its results are not a substitute for production evaluation with real-world traffic.

## Docker

Build the image:

```bash
docker build -t customer-support-agent .
```

Run the container:

```bash
docker run --rm -p 8000:8000 customer-support-agent
```

## Deployment

The application is deployed on Render using Docker.

- Live service: https://intelligent-customer-support-agent-01yp.onrender.com
- Swagger documentation: https://intelligent-customer-support-agent-01yp.onrender.com/docs
- Health endpoint: https://intelligent-customer-support-agent-01yp.onrender.com/health

Configure the required environment variables in the Render dashboard before deployment.

### Deployment Considerations

The current Render Free deployment uses SQLite on the container filesystem. Free-instance filesystem data is ephemeral and may not survive restarts or redeployments.

For reliable persistent storage, migrate to PostgreSQL or another managed database.

## Security and Limitations

This project is a portfolio demonstration, not a production-ready customer support platform.

- Customer IDs are identifiers, not a substitute for real customer authentication.
- Administrator endpoints use API-key authentication.
- Refund approval simulates a state transition; it does not transfer money.
- No external shipping provider or payment gateway is connected.
- Synthetic customer and order data are used.
- Production deployment would require stronger authentication, authorization, rate limiting, monitoring, and durable database infrastructure.

Never use real customer information in this demonstration.

## Project Purpose

This project demonstrates practical backend engineering and applied AI concepts:

- Agentic workflows and tool integration
- Deterministic business-rule enforcement
- Human-in-the-loop decision systems
- Stateful API design
- Database persistence
- Access control and auditability
- Automated testing
- Docker-based deployment

## Author

**Lokesh Bhandari**

GitHub: https://github.com/LLL2004se/intelligent-customer-support-agent
