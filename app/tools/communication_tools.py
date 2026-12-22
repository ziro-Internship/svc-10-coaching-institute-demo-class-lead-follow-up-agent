
"""Communication tools for coaching institute follow-ups."""

import json

from langchain_core.tools import tool


MESSAGE_TEMPLATES = {
    "initial_enquiry": (
        "Hello {name}, thank you for your interest in "
        "{course}. Our admissions team can help you with "
        "course details and demo-class information."
    ),
    "demo_reminder": (
        "Hello {name}, this is a reminder about your "
        "{course} demo class. We look forward to seeing you!"
    ),
    "post_demo": (
        "Hello {name}, thank you for attending the "
        "{course} demo class. We would love to hear "
        "your feedback. Do you have any questions?"
    ),
    "enrolment_followup": (
        "Hello {name}, we hope you enjoyed learning about "
        "{course}. Please let us know if you need any "
        "additional information about enrolment."
    ),
}


@tool
def draft_followup_message(
    student_name: str,
    course_name: str,
    message_type: str
) -> str:
    """Generate a personalized coaching institute follow-up message.

    Supported message types:
    initial_enquiry, demo_reminder, post_demo,
    enrolment_followup.
    """

    name = student_name.strip()
    course = course_name.strip()

    if not name or not course:
        return json.dumps({
            "success": False,
            "error": "Student name and course name are required."
        })

    if message_type not in MESSAGE_TEMPLATES:
        return json.dumps({
            "success": False,
            "error": "Unsupported message type."
        })

    message = MESSAGE_TEMPLATES[message_type].format(
        name=name,
        course=course
    )

    return json.dumps({
        "success": True,
        "channel": "WhatsApp (demo only)",
        "message_type": message_type,
        "recipient_name": name,
        "course": course,
        "message": message,
        "sent": False
    }, ensure_ascii=False)
