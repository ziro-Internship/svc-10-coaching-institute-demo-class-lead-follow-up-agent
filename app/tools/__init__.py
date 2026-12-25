
"""Tools available to the coaching institute agent."""

from app.tools.example_tool import (
    lookup_record,
    send_message
)

from app.tools.coaching_tools import (
    lookup_lead,
    search_courses
)

from app.tools.communication_tools import (
    draft_followup_message
)

from app.tools.payment_tools import (
    lookup_course_fee,
    prepare_payment_request
)

from app.tools.calendar_tools import (
    find_demo_sessions,
    book_demo_session
)

from app.tools.document_tools import (
    search_project_documents
)


TOOLS = [
    lookup_record,
    send_message,
    lookup_lead,
    search_courses,
    draft_followup_message,
    lookup_course_fee,
    prepare_payment_request,
    find_demo_sessions,
    book_demo_session,
    search_project_documents
]


# Tools requiring human approval.
NEEDS_APPROVAL = {
    "send_message",
    "book_demo_session",
    "prepare_payment_request"
}