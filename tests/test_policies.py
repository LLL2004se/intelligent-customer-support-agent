
from datetime import datetime, timedelta, timezone

from app.services.policies import (
    cancellation_eligibility,
    refund_eligibility,
)


def test_cancellation_requires_processing():
    assert cancellation_eligibility({"status": "processing"})[0]
    assert not cancellation_eligibility({"status": "shipped"})[0]


def test_refund_requires_delivery():
    assert not refund_eligibility(
        {"status": "shipped", "delivered_at": None}
    )[0]


def test_refund_rejects_missing_delivery_date():
    allowed, reason = refund_eligibility(
        {"status": "delivered", "delivered_at": None, "amount": 50}
    )
    assert not allowed
    assert "unavailable" in reason.lower()


def test_refund_rejects_invalid_delivery_date():
    allowed, reason = refund_eligibility(
        {"status": "delivered", "delivered_at": "invalid-date", "amount": 50}
    )
    assert not allowed
    assert "invalid" in reason.lower()


def test_refund_rejects_future_delivery_date():
    future_date = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()

    allowed, reason = refund_eligibility(
        {"status": "delivered", "delivered_at": future_date, "amount": 50}
    )
    assert not allowed
    assert "future" in reason.lower()


def test_refund_accepts_naive_timestamp_as_utc():
    delivered = (datetime.now(timezone.utc) - timedelta(days=5))
    naive_timestamp = delivered.replace(tzinfo=None).isoformat()

    allowed, _ = refund_eligibility(
        {"status": "delivered", "delivered_at": naive_timestamp, "amount": 50}
    )
    assert allowed


def test_high_value_refund_requires_manual_review():
    delivered = (datetime.now(timezone.utc) - timedelta(days=5)).isoformat()

    allowed, reason = refund_eligibility(
        {"status": "delivered", "delivered_at": delivered, "amount": 250}
    )
    assert allowed
    assert "manual review" in reason.lower()
