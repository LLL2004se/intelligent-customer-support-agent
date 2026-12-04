from app.services.agent import handle_message

def test_order_status():
    r = handle_message("CUST-0001","t1","Where is ORD-0001?")
    assert r["status"] == "completed"

def test_wrong_customer_blocked():
    r = handle_message("CUST-0002","t2","Track ORD-0001")
    assert r["status"] == "failed"
    assert "does not belong" in r["reply"]

def test_cancel_requests_approval():
    r = handle_message("CUST-0001","t3","Cancel ORD-0001")
    assert r["status"] == "pending_approval"

def test_refund_requests_approval():
    r = handle_message("CUST-0004","t4","Refund ORD-0004")
    assert r["status"] == "pending_approval"

def test_escalation():
    assert handle_message("CUST-0001","t5","I need a human agent")["status"] == "escalated"

def test_clarification():
    assert handle_message("CUST-0001","t6","Hello")["status"] == "needs_clarification"
