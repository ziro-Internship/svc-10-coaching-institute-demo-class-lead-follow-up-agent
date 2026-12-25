
from fastapi.testclient import TestClient

from app.api import app
from app.graph import build_graph
from app.llm import OfflineLLM

# Use a deterministic offline model for automated API tests.
# This prevents tests from depending on Gemini responses.
import app.api as api_module

api_module.graph = build_graph(OfflineLLM())

client = TestClient(app)


def test_health():
    assert client.get("/health").json() == {"ok": True}


def test_chat_and_approve():
    r = client.post(
        "/chat",
        json={
            "thread_id": "api1",
            "message": "send Asha: meeting at 5"
        }
    ).json()

    assert r["pending_action"]["name"] == "send_message"

    r = client.post(
        "/approve",
        json={
            "thread_id": "api1",
            "approve": True
        }
    ).json()

    assert "(demo) message to Asha" in r["reply"]
