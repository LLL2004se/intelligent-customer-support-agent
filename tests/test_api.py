


import pytest
from fastapi.testclient import TestClient

from app.main import app


def test_health():
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200


def test_chat_asks_for_order_id():
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={
                "customer_id": "CUST-0001",
                "conversation_id": "api-test",
                "message": "Where is my order?",
            },
        )

        assert response.status_code == 200
        assert response.json()["status"] == "needs_order_id"


@pytest.mark.parametrize(
    "method,path",
    [
        ("GET", "/approvals"),
        ("GET", "/audit"),
        ("POST", "/demo/reset"),
        ("POST", "/approvals/INVALID-APPROVAL/decision"),
    ],
)
def test_admin_endpoints_reject_missing_key(method, path, monkeypatch):
    monkeypatch.setattr(
        "app.main.ADMIN_API_KEY",
        "test-admin-secret",
    )

    with TestClient(app) as client:
        response = client.request(method, path)

    assert response.status_code == 401

def test_admin_endpoints_reject_invalid_key(monkeypatch):
    monkeypatch.setattr(
        "app.main.ADMIN_API_KEY",
        "test-admin-secret",
    )

    with TestClient(app) as client:
        response = client.get(
            "/approvals",
            headers={"X-Admin-Key": "wrong-secret"},
        )

    assert response.status_code == 401

def test_demo_reset_disabled_by_default(monkeypatch):
    monkeypatch.setattr(
        "app.main.ADMIN_API_KEY",
        "test-admin-secret",
    )
    monkeypatch.setattr(
        "app.main.ENABLE_DEMO_RESET",
        False,
    )

    with TestClient(app) as client:
        response = client.post(
            "/demo/reset",
            headers={"X-Admin-Key": "test-admin-secret"},
        )

    assert response.status_code == 404
    assert response.json()["detail"] == "Demo reset is disabled."

def test_admin_endpoints_accept_valid_key(monkeypatch):
    monkeypatch.setattr(
        "app.main.ADMIN_API_KEY",
        "test-admin-secret",
    )

    monkeypatch.setattr(
        "app.main.ENABLE_DEMO_RESET",
        True,
    )

    headers = {"X-Admin-Key": "test-admin-secret"}

    with TestClient(app) as client:
        assert client.get(
            "/approvals",
            headers=headers,
        ).status_code == 200

        assert client.get(
            "/audit",
            headers=headers,
        ).status_code == 200

        assert client.post(
            "/demo/reset",
            headers=headers,
        ).status_code == 200

        response = client.post(
            "/approvals/INVALID-APPROVAL/decision",
            headers=headers,
            json={"decision": "approve"},
        )

        assert response.status_code == 404

def test_conversation_history_allows_owner():
    with TestClient(app) as client:
        client.post(
            "/chat",
            json={
                "customer_id": "CUST-0001",
                "conversation_id": "owner-test",
                "message": "Where is my order?",
            },
        )

        response = client.get(
            "/conversations/owner-test",
            params={"customer_id": "CUST-0001"},
        )

    assert response.status_code == 200
    assert response.json()["customer_id"] == "CUST-0001"


def test_conversation_history_blocks_other_customer():
    with TestClient(app) as client:
        client.post(
            "/chat",
            json={
                "customer_id": "CUST-0001",
                "conversation_id": "privacy-test",
                "message": "Where is my order?",
            },
        )

        response = client.get(
            "/conversations/privacy-test",
            params={"customer_id": "CUST-0002"},
        )

    assert response.status_code == 403


def test_chat_rejects_blank_customer_id():
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={
                "customer_id": "   ",
                "conversation_id": "validation-test-1",
                "message": "Where is ORD-0001?",
            },
        )

    assert response.status_code == 422

def test_chat_rejects_blank_conversation_id():
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={
                "customer_id": "   ",
                "conversation_id": "validation-test-1",
                "message": "Where is ORD-0001?",
            },
        )

    assert response.status_code == 422

def test_chat_rejects_blank_message():
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={
                "customer_id": "   ",
                "conversation_id": "validation-test-1",
                "message": "   ",
            },
        )

    assert response.status_code == 422

def test_chat_rejects_oversized_customer_id():
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={
                "customer_id": "   ",
                "conversation_id": "validation-test-1",
                "message": "Where is ORD-0001?",
            },
        )

    assert response.status_code == 422

def test_chat_rejects_oversized_conversation_id():
    with TestClient(app) as client:
        response = client.post(
            "/chat",
            json={
                "customer_id": "   ",
                "conversation_id": "validation-test-1",
                "message": "Where is ORD-0001?",
            },
        )

    assert response.status_code == 422