
"""Tools available to the coaching institute agent."""

from app.tools.example_tool import lookup_record, send_message

from app.tools.coaching_tools import (
    lookup_lead,
    search_courses
)

TOOLS = [
    lookup_record,
    send_message,
    lookup_lead,
    search_courses
]

# Tools requiring human approval.
NEEDS_APPROVAL = {
    "send_message"
}
