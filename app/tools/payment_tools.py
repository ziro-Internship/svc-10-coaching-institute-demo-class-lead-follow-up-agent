
"""Demo payment and course fee tools."""

import json
from pathlib import Path

from langchain_core.tools import tool


DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_courses():
    """Load course records safely."""

    path = DATA_DIR / "courses.json"

    if not path.exists():
        return []

    try:
        data = json.loads(path.read_text(encoding="utf-8"))

        return data if isinstance(data, list) else []

    except (OSError, json.JSONDecodeError):
        return []


def validate_course_fee(course):
    """Check whether course fee information is valid."""

    fees = course.get("fees_inr")

    if (
        not isinstance(fees, (int, float))
        or isinstance(fees, bool)
        or fees <= 0
    ):
        return False

    return True


@tool
def lookup_course_fee(course_query: str) -> str:
    """Find course fees using course name or course ID."""

    if not isinstance(course_query, str) or not course_query.strip():
        return json.dumps({
            "success": False,
            "error": "Course query is required."
        })

    query = course_query.strip().lower()

    results = []

    for course in load_courses():

        if not isinstance(course, dict):
            continue

        if not course.get("is_active", False):
            continue

        searchable = (
            str(course.get("course_name", "")) + " " +
            str(course.get("course_id", "")) + " " +
            str(course.get("category", ""))
        ).lower()

        if query in searchable:

            # Reject invalid fee records.
            if not validate_course_fee(course):
                continue

            results.append({
                "course_id": course.get("course_id"),
                "course_name": course.get("course_name"),
                "duration_weeks": course.get("duration_weeks"),
                "fees_inr": course.get("fees_inr")
            })

    return json.dumps({
        "success": True,
        "courses": results
    }, ensure_ascii=False)


@tool
def prepare_payment_request(
    student_name: str,
    course_query: str
) -> str:
    """Prepare a simulated course payment summary.

    Does not initiate or process an actual payment.
    Requires human approval through the graph workflow.
    """

    # Validate input types and required fields.
    if (
        not isinstance(student_name, str)
        or not isinstance(course_query, str)
    ):
        return json.dumps({
            "success": False,
            "error": "Student name and course must be valid text."
        })

    name = student_name.strip()
    query = course_query.strip().lower()

    if not name or not query:
        return json.dumps({
            "success": False,
            "error": "Student name and course are required."
        })

    if len(name) > 100:
        return json.dumps({
            "success": False,
            "error": "Student name is too long."
        })

    matches = [
        course for course in load_courses()
        if isinstance(course, dict)
        and course.get("is_active", False)
        and (
            query in str(course.get("course_name", "")).lower()
            or query == str(course.get("course_id", "")).lower()
        )
    ]

    if not matches:
        return json.dumps({
            "success": False,
            "error": "Course not found."
        })

    # Avoid selecting an arbitrary course when
    # the search matches multiple records.
    if len(matches) > 1:
        return json.dumps({
            "success": False,
            "error": (
                "Multiple courses matched. "
                "Please provide the exact course name or ID."
            )
        })

    course = matches[0]

    # Validate fee information before preparing summary.
    if not validate_course_fee(course):
        return json.dumps({
            "success": False,
            "error": "Invalid course fee information."
        })

    fees = course["fees_inr"]

    return json.dumps({
        "success": True,
        "student_name": name,
        "course_name": course["course_name"],
        "amount_inr": fees,
        "payment_reference": (
            f"DEMO-{course['course_id']}"
        ),
        "payment_status": "not_initiated",
        "payment_mode": "Demo only",
        "message": (
            "This is a simulated payment summary. "
            "No actual payment has been processed."
        )
    }, ensure_ascii=False)
