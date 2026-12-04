import uuid
import sqlite3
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
    if action not in ("cancel", "refund"):
        return {"ok": False, "error": "Invalid action requested."}

    if not idempotency_key or not idempotency_key.strip():
        return {"ok": False, "error": "A valid idempotency key is required."}

    check = check_eligibility(order_id, customer_id, action)

    if not check["ok"]:
        return check

    if not check["eligible"]:
        return {"ok": False, "error": check["reason"]}

    approval_id = "APR-" + uuid.uuid4().hex[:10].upper()

    try:
        with connect() as c:
            c.execute(
                "INSERT INTO approvals VALUES(?,?,?,?,?,?,?,?,?,?)",
                (
                    approval_id,
                    conversation_id,
                    customer_id,
                    order_id,
                    action,
                    "pending",
                    idempotency_key,
                    check["reason"],
                    now(),
                    None,
                ),
            )

    except sqlite3.IntegrityError as exc:
        if "UNIQUE constraint failed: approvals.idempotency_key" in str(exc):
            return {
                "ok": False,
                "error": "This request has already been submitted. Duplicate action blocked.",
            }
        raise

    audit(
        "approval_requested",
        {
            "approval_id": approval_id,
            "order_id": order_id,
            "action": action,
        },
        conversation_id,
        customer_id,
    )

    return {
        "ok": True,
        "approval_id": approval_id,
        "status": "pending",
        "message": (
            f"Your {action} request is eligible and has been sent for approval. "
            "No order change has happened yet."
        ),
    }


def decide_approval(approval_id, decision):
    if decision not in ("approve", "reject"):
        return {"ok": False, "error": "Invalid approval decision."}

    audit_event = None
    audit_details = {}

    with connect() as c:
        # Serialize approval decisions and order updates.
        c.execute("BEGIN IMMEDIATE")

        row = c.execute(
            "SELECT * FROM approvals WHERE approval_id=?",
            (approval_id,)
        ).fetchone()

        if not row:
            return {"ok": False, "error": "Approval request not found."}

        if row["status"] != "pending":
            return {
                "ok": False,
                "error": f"This request has already been {row['status']}."
            }

        if decision == "reject":
            c.execute(
                "UPDATE approvals SET status='rejected', decided_at=? "
                "WHERE approval_id=? AND status='pending'",
                (now(), approval_id)
            )
            status = "rejected"
            result = {
                "ok": True,
                "approval_id": approval_id,
                "status": status
            }
            audit_event = "approval_decided"
            audit_details = {
                "approval_id": approval_id,
                "decision": decision
            }

        else:
            if row["action"] not in ("cancel", "refund"):
                return {
                    "ok": False,
                    "error": "Invalid action in approval request."
                }

            order = c.execute(
                "SELECT * FROM orders WHERE order_id=?",
                (row["order_id"],)
            ).fetchone()

            if not order:
                allowed = False
                reason = "The order no longer exists."
            else:
                order = dict(order)

                if order["customer_id"] != row["customer_id"]:
                    allowed = False
                    reason = "The order ownership could not be verified."
                elif row["action"] == "cancel":
                    allowed, reason = cancellation_eligibility(order)
                else:
                    allowed, reason = refund_eligibility(order)

            if not allowed:
                c.execute(
                    "UPDATE approvals SET status='rejected', decided_at=? "
                    "WHERE approval_id=? AND status='pending'",
                    (now(), approval_id)
                )

                result = {
                    "ok": False,
                    "approval_id": approval_id,
                    "status": "rejected",
                    "error": (
                        "Approval denied because the order no longer "
                        f"meets the policy: {reason}"
                    )
                }

                audit_event = "approval_invalidated"
                audit_details = {
                    "approval_id": approval_id,
                    "reason": reason
                }

            else:
                expected_status = (
                    "processing" if row["action"] == "cancel" else "delivered"
                )

                if row["action"] == "cancel":
                    update = c.execute(
                        "UPDATE orders SET status='cancelled', "
                        "tracking_status='Order cancelled' "
                        "WHERE order_id=? AND status='processing'",
                        (row["order_id"],)
                    )
                else:
                    update = c.execute(
                        "UPDATE orders SET status='refunded' "
                        "WHERE order_id=? AND status='delivered'",
                        (row["order_id"],)
                    )

                if update.rowcount != 1:
                    c.execute(
                        "UPDATE approvals SET status='rejected', decided_at=? "
                        "WHERE approval_id=? AND status='pending'",
                        (now(), approval_id)
                    )

                    result = {
                        "ok": False,
                        "approval_id": approval_id,
                        "status": "rejected",
                        "error": (
                            "The order changed during approval. "
                            "The request was rejected."
                        )
                    }

                    audit_event = "approval_invalidated"
                    audit_details = {
                        "approval_id": approval_id,
                        "expected_order_status": expected_status
                    }

                else:
                    c.execute(
                        "UPDATE approvals SET status='approved', decided_at=? "
                        "WHERE approval_id=? AND status='pending'",
                        (now(), approval_id)
                    )

                    result = {
                        "ok": True,
                        "approval_id": approval_id,
                        "status": "approved"
                    }

                    audit_event = "approval_decided"
                    audit_details = {
                        "approval_id": approval_id,
                        "decision": decision
                    }

    audit(
        audit_event,
        audit_details,
        row["conversation_id"],
        row["customer_id"]
    )

    return result
