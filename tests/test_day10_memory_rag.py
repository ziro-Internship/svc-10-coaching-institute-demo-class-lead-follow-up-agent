
from langchain_core.messages import (
    AIMessage,
    HumanMessage
)

from app.graph import build_graph
from app.tools.document_tools import (
    search_project_documents
)


class MemoryAwareLLM:
    """Simple test LLM that checks previous conversation messages."""

    def bind_tools(self, tools):
        self.tools = tools
        return self

    def invoke(self, messages):

        previous_messages = [
            message
            for message in messages
            if isinstance(message, HumanMessage)
        ]

        current_message = previous_messages[-1].content

        previous_text = " ".join(
            str(message.content)
            for message in previous_messages[:-1]
        )

        if "My name is Ravi" in previous_text:
            return AIMessage(
                content="I remember your name is Ravi."
            )

        return AIMessage(
            content="Hello! I am your coaching institute assistant."
        )


def test_conversation_memory_persists():

    graph = build_graph(MemoryAwareLLM())

    config = {
        "configurable": {
            "thread_id": "day10-memory-test"
        }
    }

    first_result = graph.invoke(
        {
            "messages": [
                HumanMessage(content="My name is Ravi.")
            ]
        },
        config
    )

    assert first_result["messages"][-1].content

    second_result = graph.invoke(
        {
            "messages": [
                HumanMessage(content="Do you remember my name?")
            ]
        },
        config
    )

    assert "Ravi" in second_result["messages"][-1].content


def test_different_threads_are_isolated():

    graph = build_graph(MemoryAwareLLM())

    graph.invoke(
        {
            "messages": [
                HumanMessage(content="My name is Ravi.")
            ]
        },
        {
            "configurable": {
                "thread_id": "student-one"
            }
        }
    )

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(content="Do you know my name?")
            ]
        },
        {
            "configurable": {
                "thread_id": "student-two"
            }
        }
    )

    assert "Ravi" not in result["messages"][-1].content


def test_rag_retrieves_relevant_documents(monkeypatch, tmp_path):

    import app.tools.document_tools as docs

    monkeypatch.setattr(
        docs,
        "PROJECT_ROOT",
        tmp_path
    )

    (tmp_path / "DATA_SCHEMA.md").write_text(
        """
# Courses

Python Programming course fees are 15000 INR.

Data Analytics course fees are 22000 INR.
""",
        encoding="utf-8"
    )

    result = search_project_documents.invoke({
        "query": "Python course fees"
    })

    assert "DATA_SCHEMA.md" in result
    assert "Python" in result
    assert "15000" in result


def test_rag_handles_empty_query():

    result = search_project_documents.invoke({
        "query": ""
    })

    assert "query" in result.lower()


def test_rag_handles_unknown_query(monkeypatch, tmp_path):

    import app.tools.document_tools as docs

    monkeypatch.setattr(
        docs,
        "PROJECT_ROOT",
        tmp_path
    )

    (tmp_path / "README.md").write_text(
        "Coaching institute agent",
        encoding="utf-8"
    )

    result = search_project_documents.invoke({
        "query": "unknownkeyword987"
    })

    assert "No relevant" in result
