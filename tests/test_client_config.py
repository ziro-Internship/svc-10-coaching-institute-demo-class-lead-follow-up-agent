
from langchain_core.messages import AIMessage, HumanMessage

from app.graph import build_graph


class CaptureLLM:
    """Simple model stub to inspect the active system prompt."""

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        self.system_prompt = messages[0].content

        return AIMessage(
            content="Client configuration loaded successfully."
        )


def test_first_client_configuration():
    model = CaptureLLM()

    graph = build_graph(
        llm=model,
        client_config_path="config/client.yaml"
    )

    graph.invoke(
        {"messages": [HumanMessage(content="Hello")]},
        {"configurable": {"thread_id": "client-one-test"}}
    )

    assert "BrightPath Coaching Institute" in model.system_prompt
    assert "Hyderabad" in model.system_prompt


def test_second_client_configuration():
    model = CaptureLLM()

    graph = build_graph(
        llm=model,
        client_config_path="config/client.second.yaml"
    )

    graph.invoke(
        {"messages": [HumanMessage(content="Hello")]},
        {"configurable": {"thread_id": "client-two-test"}}
    )

    assert "NorthStar Learning Academy" in model.system_prompt
    assert "Bengaluru" in model.system_prompt

    assert "BrightPath Coaching Institute" not in model.system_prompt
