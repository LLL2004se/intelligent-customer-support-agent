import json
import secrets
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI, HTTPException, Depends, Header
from contextlib import asynccontextmanager
from app.config import APP_NAME, ADMIN_API_KEY, ENABLE_DEMO_RESET
from app.models import ChatRequest, ChatResponse, ApprovalDecision
from app.services.seed import seed_data
from app.services.agent import handle_message
from app.services.repository import (
    add_message,
    get_conversation,
    history,
    list_approvals,
    list_audit,
    save_conversation,
    audit,
)
from app.services.tools import decide_approval, lookup_order

def require_admin(
    x_admin_key: str | None = Header(default=None, alias="X-Admin-Key")
):
    if not ADMIN_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="Administrator API key is not configured.",
        )

    if not x_admin_key or not secrets.compare_digest(
        x_admin_key, ADMIN_API_KEY
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing administrator API key.",
        )

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_data()
    yield

app = FastAPI(
    title=APP_NAME,
    version="1.0.0",
    description="Stateful support agent with typed tools and deterministic policy gates.",
    lifespan=lifespan,
)

@app.get("/health")
def health():
    return {"status": "ok", "service": APP_NAME}


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    existing = get_conversation(payload.conversation_id)

    if existing and existing["customer_id"] != payload.customer_id:
        raise HTTPException(
            status_code=403,
            detail="Conversation belongs to another customer.",
        )

    state = json.loads(existing["state_json"]) if existing else {"turns": 0}

    add_message(payload.conversation_id, "user", payload.message)

    result = handle_message(
        payload.customer_id,
        payload.conversation_id,
        payload.message,
    )

    state["turns"] = state.get("turns", 0) + 1
    state["last_intent"] = result["intent"]
    state["last_status"] = result["status"]

    save_conversation(
        payload.conversation_id,
        payload.customer_id,
        state,
    )

    add_message(
        payload.conversation_id,
        "assistant",
        result["reply"],
    )

    audit(
        "chat_turn",
        {
            "intent": result["intent"],
            "status": result["status"],
            "turn": state["turns"],
        },
        payload.conversation_id,
        payload.customer_id,
    )

    return ChatResponse(
        conversation_id=payload.conversation_id,
        **result,
    )


@app.get("/orders/{order_id}")
def order_details(order_id: str, customer_id: str):
    result = lookup_order(order_id.upper(), customer_id)

    if not result["ok"]:
        code = 404 if "find" in result["error"] else 403
        raise HTTPException(status_code=code, detail=result["error"])

    return result["order"]


@app.get("/conversations/{conversation_id}")
def conversation_history(
    conversation_id: str,
    customer_id: str,
):
    item = get_conversation(conversation_id)

    if not item:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found.",
        )

    if item["customer_id"] != customer_id:
        raise HTTPException(
            status_code=403,
            detail="Conversation belongs to another customer.",
        )

    return {
        "conversation_id": conversation_id,
        "customer_id": item["customer_id"],
        "state": json.loads(item["state_json"]),
        "messages": history(conversation_id, 100),
    }


@app.get("/approvals", dependencies=[Depends(require_admin)])
def approvals(status: str = "pending"):
    return {
        "approvals": list_approvals(
            None if status == "all" else status
        )
    }


@app.post(
    "/approvals/{approval_id}/decision",
    dependencies=[Depends(require_admin)],
)
def approval_decision(
    approval_id: str,
    payload: ApprovalDecision,
):
    result = decide_approval(approval_id, payload.decision)

    if not result["ok"]:
        code = (
            404
            if "not found" in result["error"]
            else 409
        )
        raise HTTPException(
            status_code=code,
            detail=result["error"],
        )

    return result


@app.get("/audit", dependencies=[Depends(require_admin)])
def audit_events(limit: int = 100):
    return {
        "events": list_audit(max(1, min(limit, 500)))
    }


@app.post("/demo/reset", dependencies=[Depends(require_admin)])
def reset_demo():
    if not ENABLE_DEMO_RESET:
        raise HTTPException(
            status_code=404,
            detail="Demo reset is disabled.",
        )

    seed_data(reset=True)

    return {
        "status": "reset",
        "message": "Synthetic demo data restored.",
    }

app.mount(
    "/",
    StaticFiles(
        directory=str(Path(__file__).resolve().parent.parent / "static"),
        html=True,
    ),
    name="frontend",
)