from datetime import datetime, timezone

def cancellation_eligibility(order):
    if order["status"] != "processing":
        return False, f"Cancellation is only allowed while an order is processing. Current status: {order['status']}."
    return True, "The order is still processing and meets the cancellation policy."

def refund_eligibility(order):
    if order["status"] != "delivered":
        return False, f"Refund requests require a delivered order. Current status: {order['status']}."
    delivered = datetime.fromisoformat(order["delivered_at"])
    age = (datetime.now(timezone.utc) - delivered).total_seconds() / 86400
    if age > 30:
        return False, "The order was delivered more than 30 days ago and is outside the refund window."
    if float(order["amount"]) > 200:
        return True, "Eligible, but the refund amount exceeds $200 and requires manual review."
    return True, "The delivered order is within the 30-day refund window."
