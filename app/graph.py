
"""LangGraph workflow for the coaching institute agent."""

import logging
import time
from pathlib import Path

from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from app.llm import get_llm
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS

from app.client_config import (
    load_client_config,
    render_client_context
)

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    Path(__file__).parent
    / "prompts"
    / "system.md"
).read_text(encoding="utf-8")


# --------------------------------------------------
# LLM RETRY HANDLING
# --------------------------------------------------

def invoke_with_retry(model, messages, max_attempts=2):
    """
    Retry temporary connection and timeout failures.

    Uses exponential backoff:
    Attempt 1 -> immediate
    Attempt 2 -> wait 0.5 seconds
    Attempt 3 -> wait 1 second

    Only temporary connection-related failures are retried.
    """

    if not isinstance(max_attempts, int) or max_attempts < 1:
        raise ValueError("max_attempts must be a positive integer.")

    for attempt in range(max_attempts):

        try:
            return model.invoke(messages)

        except (TimeoutError, ConnectionError):

            if attempt == max_attempts - 1:
                logger.exception(
                    "LLM invocation failed after %s attempts.",
                    max_attempts
                )
                raise

            delay = 0.5 * (2 ** attempt)

            logger.warning(
                "Temporary LLM connection failure. "
                "Retrying attempt %s of %s after %.1f seconds.",
                attempt + 2,
                max_attempts,
                delay
            )

            time.sleep(delay)


# --------------------------------------------------
# GRAPH CONSTRUCTION
# --------------------------------------------------

def build_graph(llm=None,
                checkpointer=None,
                client_config_path=None):
    # Load the active client's configuration.
    client_config = load_client_config(client_config_path)

    # Add client-specific information to the system prompt.
    system_prompt = render_client_context(
        SYSTEM_PROMPT,
        client_config
    )

    # Preserve mandatory approval guardrails.
    needs_approval = (
        set(NEEDS_APPROVAL)
        | set(client_config.get("needs_approval", []))
    )

    # Initialize the LLM and connect available tools.
    model = (llm or get_llm()).bind_tools(TOOLS)

    # NODE 1: Agent reasoning
    def agent(state: AgentState):

        try:
            reply = invoke_with_retry(
                model,
                [
                    SystemMessage(content=system_prompt),
                    *state["messages"]
                ]
            )

            return {
                "messages": [reply],
                "route_status": (
                    "tool_requested"
                    if reply.tool_calls
                    else "completed"
                ),
                "last_error": None
            }

        except Exception as error:

            logger.exception("Agent execution failed.")

            return {
                "route_status": "error",
                "last_error": str(error),
                "messages": [
                    AIMessage(
                        content=(
                            "I encountered a temporary problem "
                            "while processing your request. "
                            "Please try again or contact an "
                            "admissions counsellor."
                        )
                    )
                ]
            }

    # NODE 2: Check whether tools are requested.
    def route_after_agent(state: AgentState):

        if state.get("route_status") == "error":
            return END

        messages = state.get("messages", [])

        if not messages:
            return END

        last_message = messages[-1]

        if (
            isinstance(last_message, AIMessage)
            and last_message.tool_calls
        ):
            return "approval"

        return END

    # NODE 3: Human approval and guardrail checks.
    def approval(state: AgentState):

        last_message = state["messages"][-1]
        tool_calls = last_message.tool_calls

        # Identify tools that require human approval.
        risky_calls = [
            call
            for call in tool_calls
            if call["name"] in needs_approval
        ]

        pending_action = state.get("pending_action")
        approved = state.get("approved", False)

        # Safe tools can execute without human approval.
        if not risky_calls:

            return {
                "pending_action": None,
                "approved": False,
                "route_status": "executing_tools"
            }

        # Guardrail: Do not execute multiple risky actions
        # in the same batch.
        if len(risky_calls) > 1:

            return {
                "pending_action": None,
                "approved": False,
                "route_status": "blocked",
                "messages": [
                    AIMessage(
                        content=(
                            "Multiple approval-required actions "
                            "were requested together. Please "
                            "handle one action at a time."
                        )
                    )
                ]
            }

        current_action = risky_calls[0]

        # Ask for human approval before execution.
        if not approved:

            return {
                "pending_action": current_action,
                "route_status": "waiting_for_approval"
            }

        # Verify that approval matches the exact action.
        if (
            not pending_action
            or not current_action.get("id")
            or pending_action.get("id") != current_action.get("id")
            or pending_action.get("name") != current_action.get("name")
        ):

            return {
                "pending_action": None,
                "approved": False,
                "route_status": "blocked",
                "messages": [
                    AIMessage(
                        content=(
                            "Approval could not be verified. "
                            "The action has been blocked. "
                            "Please submit the request again."
                        )
                    )
                ]
            }

        # Approval is valid. Allow tool execution.
        return {
            "pending_action": None,
            "approved": False,
            "route_status": "executing_tools"
        }

    # NODE 4: Decide whether to wait or execute.
    def route_after_approval(state: AgentState):

        if state.get("pending_action"):
            return END

        if state.get("route_status") == "blocked":
            return END

        return "tools"

    # --------------------------------------------------
    # CREATE STATE GRAPH
    # --------------------------------------------------

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", agent)
    workflow.add_node("approval", approval)
    workflow.add_node("tools", ToolNode(TOOLS))

    workflow.add_edge(START, "agent")

    workflow.add_conditional_edges(
        "agent",
        route_after_agent,
        ["approval", END]
    )

    workflow.add_conditional_edges(
        "approval",
        route_after_approval,
        ["tools", END]
    )

    workflow.add_edge("tools", "agent")

    # Compile with memory checkpointing.
    return workflow.compile(
        checkpointer=checkpointer or MemorySaver()
    )


# --------------------------------------------------
# MANUAL TERMINAL TESTING
# --------------------------------------------------

if __name__ == "__main__":

    from dotenv import load_dotenv
    from langchain_core.messages import HumanMessage

    load_dotenv()

    logging.basicConfig(level=logging.INFO)

    graph = build_graph()

    config = {
        "configurable": {
            "thread_id": "coaching-agent"
        }
    }

    print("Coaching Institute AI Agent Started")

    while True:

        user_input = input("\nStudent: ").strip()

        if user_input.lower() in ["exit", "quit"]:
            break

        if not user_input:
            print("Please enter a message.")
            continue

        result = graph.invoke(
            {
                "messages": [
                    HumanMessage(content=user_input)
                ]
            },
            config
        )

        if result.get("pending_action"):

            pending_action = result["pending_action"]

            print("\nHuman approval required:")
            print(pending_action)

            decision = input(
                "Approve action? (yes/no): "
            ).strip().lower()

            if decision == "yes":

                graph.update_state(
                    config,
                    {"approved": True},
                    as_node="agent"
                )

                result = graph.invoke(None, config)

            elif decision == "no":

                # Close the pending tool call so it does not
                # remain unresolved in conversation history.
                graph.update_state(
                    config,
                    {
                        "messages": [
                            ToolMessage(
                                content=(
                                    "The human reviewer rejected "
                                    "this action."
                                ),
                                tool_call_id=pending_action["id"]
                            )
                        ],
                        "pending_action": None,
                        "approved": False,
                        "route_status": "cancelled"
                    }
                )

                print("Action cancelled.")
                continue

            else:

                print("Invalid decision. Enter yes or no.")
                continue

        # Display clean text instead of Python content blocks.
        content = result["messages"][-1].content

        if isinstance(content, list):

            text_response = "\n".join(
                block["text"]
                for block in content
                if isinstance(block, dict)
                and block.get("type") == "text"
            )

        else:
            text_response = content

        print("\nAgent:", text_response)
