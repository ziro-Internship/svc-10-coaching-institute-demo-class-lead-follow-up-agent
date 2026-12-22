
from langchain_core.messages import HumanMessage

from app.graph import build_graph
from app.llm import OfflineLLM


def run(graph, thread, message):

    return graph.invoke(
        {
            "messages": [
                HumanMessage(content=message)
            ]
        },
        {
            "configurable": {
                "thread_id": thread
            }
        }
    )


def test_agent_graph_runs():

    graph = build_graph(OfflineLLM())

    result = run(
        graph,
        "day9-test-1",
        "hello"
    )

    assert result["messages"][-1].content
    assert result["route_status"] == "completed"


def test_lookup_tool_executes():

    graph = build_graph(OfflineLLM())

    result = run(
        graph,
        "day9-test-2",
        "find Hyderabad"
    )

    assert "Here is what I found" in (
        result["messages"][-1].content
    )

    assert result["route_status"] == "completed"


def test_human_approval_required():

    graph = build_graph(OfflineLLM())

    result = run(
        graph,
        "day9-test-3",
        "send Ravi: Your demo is scheduled"
    )

    assert result["pending_action"] is not None

    assert (
        result["route_status"]
        == "waiting_for_approval"
    )


def test_graph_handles_normal_questions():

    graph = build_graph(OfflineLLM())

    result = run(
        graph,
        "day9-test-4",
        "What can you help me with?"
    )

    assert result["messages"][-1].content
    assert result.get("pending_action") is None
