from datetime import datetime, timezone


def cancellation_eligibility(order):
    if order["status"] != "processing":
        return False, (
            "Cancellation is only allowed while an order is processing. "
            f"Current status: {order['status']}."
        )

    return True, "The order is still processing and meets the cancellation policy."


def refund_eligibility(order):
    if order["status"] != "delivered":
        return False, (
            "Refund requests require a delivered order. "
            f"Current status: {order['status']}."
        )

    delivered_at = order["delivered_at"]

    if not delivered_at:
        return False, "The delivery date is unavailable. Please contact support."

    try:
        delivered = datetime.fromisoformat(delivered_at)

        # Treat timestamps without timezone information as UTC.
        if delivered.tzinfo is None:
            delivered = delivered.replace(tzinfo=timezone.utc)

        delivered = delivered.astimezone(timezone.utc)

    except (TypeError, ValueError):
        return False, "The delivery date is invalid. Please contact support."

    now_utc = datetime.now(timezone.utc)
    age_days = (now_utc - delivered).total_seconds() / 86400

    if age_days < 0:
        return False, "The delivery date is in the future. Please contact support."

    if age_days > 30:
        return False, (
            "The order was delivered more than 30 days ago "
            "and is outside the refund window."
        )

    if float(order["amount"]) > 200:
        return True, (
            "Eligible, but the refund amount exceeds $200 "
            "and requires manual review."
        )

    return True, "The delivered order is within the 30-day refund window."
