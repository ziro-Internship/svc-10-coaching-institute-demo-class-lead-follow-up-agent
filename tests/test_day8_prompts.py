
import json

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.runnables import RunnableLambda

from app.graph import build_graph
from app.prompts.intent import classify_lead_intent
from app.prompts.schemas import LeadIntent


def test_structured_output_course_enquiry():

    response = {
        "intent": "course_enquiry",
        "student_name": "Ravi",
        "course_query": "Python",
        "preferred_date": None,
        "requires_human": False,
        "missing_information": [],
        "summary": "Ravi is interested in a Python course."
    }

    fake_llm = RunnableLambda(
        lambda _: AIMessage(content=json.dumps(response))
    )

    result = classify_lead_intent(
        fake_llm,
        "Hi, I am Ravi. I want to join Python."
    )

    assert isinstance(result, LeadIntent)
    assert result.intent == "course_enquiry"
    assert result.student_name == "Ravi"
    assert result.course_query == "Python"


def test_structured_output_human_escalation():

    response = {
        "intent": "human_support",
        "student_name": "Asha",
        "course_query": None,
        "preferred_date": None,
        "requires_human": True,
        "missing_information": [],
        "summary": "Asha needs scholarship assistance."
    }

    fake_llm = RunnableLambda(
        lambda _: AIMessage(content=json.dumps(response))
    )

    result = classify_lead_intent(
        fake_llm,
        "I need a scholarship."
    )

    assert result.requires_human is True
    assert result.intent == "human_support"


class CourseLookupLLM:

    def bind_tools(self, tools):
        self.tools = tools
        return self

    def invoke(self, messages):

        last = messages[-1]

        if isinstance(last, ToolMessage):
            return AIMessage(
                content=f"Lead lookup complete: {last.content}"
            )

        return AIMessage(
            content="",
            tool_calls=[
                {
                    "name": "lookup_lead",
                    "args": {"query": "LED0001"},
                    "id": "day8-test-call"
                }
            ]
        )


def test_langchain_tool_call_runs_end_to_end():

    graph = build_graph(llm=CourseLookupLLM())

    result = graph.invoke(
        {
            "messages": [
                HumanMessage(content="Find lead LED0001")
            ]
        },
        {
            "configurable": {
                "thread_id": "day8-tool-test"
            }
        }
    )

    reply = result["messages"][-1].content

    assert "Lead lookup complete" in reply
    assert "LED0001" in reply
    assert result.get("pending_action") is None
