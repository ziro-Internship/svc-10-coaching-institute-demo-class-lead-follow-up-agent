
import json

from langchain_core.messages import HumanMessage

from app.graph import build_graph
from app.llm import OfflineLLM

from app.tools.example_tool import send_message
from app.tools.payment_tools import prepare_payment_request


def test_message_rejects_empty_recipient():

    result = send_message.invoke({
        "to": " ",
        "text": "Hello"
    })

    data = json.loads(result)

    assert data["success"] is False
    assert "Recipient" in data["error"]


def test_message_rejects_empty_content():

    result = send_message.invoke({
        "to": "Ravi",
        "text": " "
    })

    data = json.loads(result)

    assert data["success"] is False
    assert "Message" in data["error"]


def test_message_rejects_long_content():

    result = send_message.invoke({
        "to": "Ravi",
        "text": "A" * 2001
    })

    data = json.loads(result)

    assert data["success"] is False
    assert "2000" in data["error"]


def test_valid_message_is_simulated():

    result = send_message.invoke({
        "to": "Ravi",
        "text": "Your demo is scheduled."
    })

    assert "(demo) message to Ravi" in result


def test_payment_rejects_empty_student():

    result = prepare_payment_request.invoke({
        "student_name": " ",
        "course_query": "Python"
    })

    data = json.loads(result)

    assert data["success"] is False


def test_payment_does_not_claim_actual_processing(monkeypatch):

    import app.tools.payment_tools as payment_tools

    monkeypatch.setattr(
        payment_tools,
        "load_courses",
        lambda: [{
            "course_id": "COURSE001",
            "course_name": "Python Programming",
            "is_active": True,
            "fees_inr": 15000
        }]
    )

    result = prepare_payment_request.invoke({
        "student_name": "Ravi",
        "course_query": "Python"
    })

    data = json.loads(result)

    assert data["success"] is True
    assert data["amount_inr"] == 15000
    assert data["payment_status"] == "not_initiated"
    assert data["payment_mode"] == "Demo only"


def test_payment_rejects_invalid_fee(monkeypatch):

    import app.tools.payment_tools as payment_tools

    monkeypatch.setattr(
        payment_tools,
        "load_courses",
        lambda: [{
            "course_id": "COURSE001",
            "course_name": "Python Programming",
            "is_active": True,
            "fees_inr": -100
        }]
    )

    result = prepare_payment_request.invoke({
        "student_name": "Ravi",
        "course_query": "Python"
    })

    data = json.loads(result)

    assert data["success"] is False
    assert "fee" in data["error"].lower()


def test_human_approval_is_required():

    graph = build_graph(OfflineLLM())

    config = {
        "configurable": {
            "thread_id": "day11-approval-test"
        }
    }

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content="send Ravi: Your demo is scheduled"
                )
            ]
        },
        config
    )

    assert result.get("pending_action") is not None

    assert (
        result["pending_action"]["name"]
        == "send_message"
    )

    assert (
        result["route_status"]
        == "waiting_for_approval"
    )


def test_approved_message_executes():

    graph = build_graph(OfflineLLM())

    config = {
        "configurable": {
            "thread_id": "day11-approved-test"
        }
    }

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(
                    content="send Ravi: Your demo is scheduled"
                )
            ]
        },
        config
    )

    assert result.get("pending_action") is not None

    graph.update_state(
        config,
        {"approved": True},
        as_node="agent"
    )

    approved_result = graph.invoke(None, config)

    assert (
        "(demo) message to Ravi"
        in approved_result["messages"][-1].content
    )

    assert approved_result.get("pending_action") is None


def test_normal_question_does_not_need_approval():

    graph = build_graph(OfflineLLM())

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(content="Hello")
            ]
        },
        {
            "configurable": {
                "thread_id": "day11-normal-test"
            }
        }
    )

    assert result.get("pending_action") is None
    assert result["route_status"] == "completed"
