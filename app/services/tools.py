import uuid
from app.db import connect
from app.services.repository import get_order, audit, now
from app.services.policies import cancellation_eligibility, refund_eligibility

def lookup_order(order_id, customer_id):
    order = get_order(order_id)
    if not order:
        return {"ok": False, "error": "I couldn't find that order. Please check the order ID."}
    if order["customer_id"] != customer_id:
        audit("unauthorized_order_lookup", {"order_id": order_id}, customer_id=customer_id)
        return {"ok": False, "error": "I can't access that order because it does not belong to your account."}
    return {"ok": True, "order": order}

def check_eligibility(order_id, customer_id, action):
    result = lookup_order(order_id, customer_id)
    if not result["ok"]:
        return result
    order = result["order"]
    allowed, reason = cancellation_eligibility(order) if action == "cancel" else refund_eligibility(order)
    return {"ok": True, "eligible": allowed, "reason": reason, "order": order}

def create_action_request(order_id, customer_id, conversation_id, action, idempotency_key):
    check = check_eligibility(order_id, customer_id, action)
    if not check["ok"]:
        return check
    if not check["eligible"]:
        return {"ok": False, "error": check["reason"]}
    approval_id = "APR-" + uuid.uuid4().hex[:10].upper()
    try:
        with connect() as c:
            c.execute("INSERT INTO approvals VALUES(?,?,?,?,?,?,?,?,?,?)",
                (approval_id, conversation_id, customer_id, order_id, action, "pending",
                 idempotency_key, check["reason"], now(), None))
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            return {"ok": False, "error": "This request has already been submitted. Duplicate action blocked."}
        raise
    audit("approval_requested", {"approval_id": approval_id, "order_id": order_id, "action": action},
          conversation_id, customer_id)
    return {"ok": True, "approval_id": approval_id, "status": "pending",
            "message": f"Your {action} request is eligible and has been sent for approval. No order change has happened yet."}

def decide_approval(approval_id, decision):
    with connect() as c:
        row = c.execute("SELECT * FROM approvals WHERE approval_id=?", (approval_id,)).fetchone()
        if not row:
            return {"ok": False, "error": "Approval request not found."}
        if row["status"] != "pending":
            return {"ok": False, "error": f"This request has already been {row['status']}."}
        status = "approved" if decision == "approve" else "rejected"
        c.execute("UPDATE approvals SET status=?,decided_at=? WHERE approval_id=?",
                  (status, now(), approval_id))
        if decision == "approve":
            if row["action"] == "cancel":
                c.execute("UPDATE orders SET status='cancelled',tracking_status='Order cancelled' WHERE order_id=?",
                          (row["order_id"],))
            else:
                c.execute("UPDATE orders SET status='refunded' WHERE order_id=?", (row["order_id"],))
    audit("approval_decided", {"approval_id": approval_id, "decision": decision},
          row["conversation_id"], row["customer_id"])
    return {"ok": True, "approval_id": approval_id, "status": status}
