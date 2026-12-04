# Intelligent Customer Support & Operations Agent

A stateful AI customer-support agent for a fictional e-commerce business. It supports order-status lookup, cancellation, and refund requests using typed tools, deterministic policy gates, human approval checkpoints, persistent conversations, and audit logs.

## Features
- Three workflows: order status, cancellation, refund request
- SQLite mock database seeded with 100 synthetic orders and 20 customers
- Persistent conversation state and message history
- Optional Groq LLM tool-calling; deterministic fallback works without an API key
- Deterministic business policies enforced in Python, never by the model
- Human approval queue for all mock write actions
- Customer ownership checks, idempotency protection, audit events
- FastAPI Swagger UI, pytest suite, Docker support

## Windows PowerShell setup
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000/docs. The app seeds demo data on first startup. No API key is required. To enable LLM classification/tool planning, add `GROQ_API_KEY` to `.env`.

## Example request
POST `/chat`
```json
{
  "customer_id": "CUST-0001",
  "conversation_id": "demo-1",
  "message": "Where is my order ORD-0001?"
}
```

## Endpoints
- `GET /health`
- `POST /chat`
- `GET /orders/{order_id}?customer_id=CUST-0001`
- `GET /conversations/{conversation_id}`
- `GET /approvals?status=pending` (`status=all` shows all)
- `POST /approvals/{approval_id}/decision` with `{"decision":"approve"}` or `{"decision":"reject"}`
- `GET /audit?limit=100`
- `POST /demo/reset`

## Demo policies
- Cancellation is allowed only while an order is `processing`.
- Refunds require `delivered` status and delivery within 30 days.
- Refunds above $200 require manual review.
- Customers can access only their own orders.
- All write actions require approval in this demo.
- Duplicate idempotency keys cannot create duplicate requests.

These are fictional demonstration policies, not real commerce policies.

## Tests and evaluation
```powershell
pytest -q
python -m scripts.evaluate
```

## Docker
```powershell
docker build -t customer-support-agent .
docker run --rm -p 8000:8000 customer-support-agent
```

## Limitations
Synthetic data only. No real payment processor, shipping provider, or customer account system is connected. Approval is simulated. Never use real customer data in this demo.
