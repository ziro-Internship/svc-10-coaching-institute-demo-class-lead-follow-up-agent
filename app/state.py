
"""Shared state for the coaching institute AI agent."""

from typing import Annotated, Any, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):

    # Conversation history
    messages: Annotated[list[BaseMessage], add_messages]

    # Human approval information
    pending_action: dict[str, Any] | None
    approved: bool

    # Workflow tracking
    route_status: str
    last_error: str | None
