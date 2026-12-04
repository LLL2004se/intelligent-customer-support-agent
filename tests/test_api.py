from fastapi.testclient import TestClient
from app.main import app

def test_health():
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200

def test_chat_asks_for_order_id():
    with TestClient(app) as client:
        r = client.post("/chat",json={"customer_id":"CUST-0001","conversation_id":"api-test","message":"Where is my order?"})
        assert r.status_code == 200
        assert r.json()["status"] == "needs_order_id"
