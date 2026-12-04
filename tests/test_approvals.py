
from app.db import connect
from app.services.tools import create_action_request, decide_approval
from app.services.repository import get_order


def create_cancel_request():
    return create_action_request(
        order_id="ORD-0001",
        customer_id="CUST-0001",
        conversation_id="approval-test-1",
        action="cancel",
        idempotency_key="approval-test-1:CUST-0001:ORD-0001:cancel",
    )


def test_approved_cancellation_updates_order():
    request = create_cancel_request()
    assert request["ok"]

    result = decide_approval(request["approval_id"], "approve")

    assert result["ok"]
    assert result["status"] == "approved"

    order = get_order("ORD-0001")
    assert order["status"] == "cancelled"
    assert order["tracking_status"] == "Order cancelled"


def test_cannot_approve_cancellation_after_order_is_shipped():
    request = create_cancel_request()
    assert request["ok"]

    # Simulate the order changing while approval is pending.
    with connect() as c:
        c.execute(
            "UPDATE orders SET status='shipped' WHERE order_id='ORD-0001'"
        )

    result = decide_approval(request["approval_id"], "approve")

    assert not result["ok"]

    order = get_order("ORD-0001")
    assert order["status"] == "shipped"


def test_approval_cannot_be_decided_twice():
    request = create_cancel_request()
    assert request["ok"]

    first = decide_approval(request["approval_id"], "approve")
    second = decide_approval(request["approval_id"], "reject")

    assert first["ok"]
    assert not second["ok"]


def test_duplicate_idempotency_key_is_blocked():
    first = create_cancel_request()
    second = create_cancel_request()

    assert first["ok"]
    assert not second["ok"]
    assert "already been submitted" in second["error"]


def test_invalid_action_is_rejected():
    result = create_action_request(
        order_id="ORD-0001",
        customer_id="CUST-0001",
        conversation_id="approval-invalid-action",
        action="delete",
        idempotency_key="invalid-action-key",
    )

    assert not result["ok"]
    assert result["error"] == "Invalid action requested."


def test_blank_idempotency_key_is_rejected():
    result = create_action_request(
        order_id="ORD-0001",
        customer_id="CUST-0001",
        conversation_id="approval-blank-key",
        action="cancel",
        idempotency_key="   ",
    )

    assert not result["ok"]
    assert result["error"] == "A valid idempotency key is required."

def test_rejected_cancellation_does_not_update_order():
    request = create_cancel_request()
    assert request["ok"]

    result = decide_approval(request["approval_id"], "reject")

    assert result["ok"]
    assert result["status"] == "rejected"

    order = get_order("ORD-0001")
    assert order["status"] == "processing"

def test_invalid_approval_decision_is_rejected():
    request = create_cancel_request()
    assert request["ok"]

    result = decide_approval(request["approval_id"], "delete")

    assert not result["ok"]
    assert result["error"] == "Invalid approval decision."

    with connect() as c:
        approval = c.execute(
            "SELECT status FROM approvals WHERE approval_id=?",
            (request["approval_id"],),
        ).fetchone()

    assert approval["status"] == "pending"

def test_refund_approval_rechecks_order_status():
    request = create_action_request(
        order_id="ORD-0004",
        customer_id="CUST-0004",
        conversation_id="refund-revalidation-test",
        action="refund",
        idempotency_key="refund-revalidation-test-key",
    )
    assert request["ok"]

    # Simulate the order status changing before approval.
    with connect() as c:
        c.execute(
            "UPDATE orders SET status='processing' WHERE order_id='ORD-0004'"
        )

    result = decide_approval(request["approval_id"], "approve")

    assert not result["ok"]
    assert result["status"] == "rejected"

    order = get_order("ORD-0004")
    assert order["status"] == "processing"