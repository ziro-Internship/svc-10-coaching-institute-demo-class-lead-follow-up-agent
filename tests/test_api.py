
from fastapi.testclient import TestClient

import app.api as api_module

from app.api import app
from app.graph import build_graph
from app.llm import OfflineLLM


# Use OfflineLLM so tests do not require a Gemini API key.
api_module.graph = build_graph(OfflineLLM())

client = TestClient(app)


def test_health():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_web_chat_page():

    response = client.get("/")

    assert response.status_code == 200
    assert "Coaching Institute AI Assistant" in response.text
    assert 'id="message"' in response.text
    assert 'id="send"' in response.text


def test_chat_and_approve():

    response = client.post(
        "/chat",
        json={
            "thread_id": "api-approve-test",
            "message": "send Asha: meeting at 5"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["pending_action"]["name"] == "send_message"
    assert data["route_status"] == "waiting_for_approval"

    response = client.post(
        "/approve",
        json={
            "thread_id": "api-approve-test",
            "approve": True
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "(demo) message to Asha" in data["reply"]
    assert data["pending_action"] is None


def test_reject_pending_action():

    response = client.post(
        "/chat",
        json={
            "thread_id": "api-reject-test",
            "message": "send Ravi: Your demo is scheduled"
        }
    )

    assert response.status_code == 200
    assert response.json()["pending_action"] is not None

    response = client.post(
        "/approve",
        json={
            "thread_id": "api-reject-test",
            "approve": False
        }
    )

    assert response.status_code == 200
    assert response.json()["pending_action"] is None
    assert response.json()["route_status"] == "cancelled"


def test_approval_without_pending_action():

    response = client.post(
        "/approve",
        json={
            "thread_id": "no-pending-action",
            "approve": True
        }
    )

    assert response.status_code == 409


def test_chat_rejects_empty_message():

    response = client.post(
        "/chat",
        json={
            "thread_id": "empty-message-test",
            "message": " "
        }
    )

    assert response.status_code == 422


def test_chat_rejects_missing_thread():

    response = client.post(
        "/chat",
        json={
            "thread_id": "",
            "message": "Hello"
        }
    )

    assert response.status_code == 422


def test_normal_chat():

    response = client.post(
        "/chat",
        json={
            "thread_id": "normal-chat-test",
            "message": "Hello"
        }
    )

    assert response.status_code == 200
    assert response.json()["reply"]
    assert response.json()["pending_action"] is None



def test_approval_rejected_when_no_action_is_pending():

    response = client.post(
        "/approve",
        json={
            "thread_id": "duplicate-approval-test",
            "approve": True
        }
    )

    assert response.status_code == 409


def test_chat_rejects_oversized_message():

    response = client.post(
        "/chat",
        json={
            "thread_id": "large-message-test",
            "message": "A" * 4001
        }
    )

    assert response.status_code == 422


def test_chat_handles_unexpected_graph_error(monkeypatch):

    def failing_graph(*args, **kwargs):
        raise RuntimeError("Internal test error")

    monkeypatch.setattr(
        api_module, "graph",
        type("FailingGraph", (), {
            "invoke": staticmethod(failing_graph)
        })()
    )

    response = client.post(
        "/chat",
        json={
            "thread_id": "api-error-test",
            "message": "Hello"
        }
    )

    assert response.status_code == 503
    assert "temporarily unavailable" in response.json()["detail"]
