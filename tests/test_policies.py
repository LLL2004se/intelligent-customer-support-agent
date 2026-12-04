from app.services.policies import cancellation_eligibility, refund_eligibility

def test_cancellation_requires_processing():
    assert cancellation_eligibility({"status":"processing"})[0]
    assert not cancellation_eligibility({"status":"shipped"})[0]

def test_refund_requires_delivery():
    assert not refund_eligibility({"status":"shipped","delivered_at":None})[0]
