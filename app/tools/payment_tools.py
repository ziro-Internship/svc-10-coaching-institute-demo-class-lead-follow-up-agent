
"""Demo payment and course fee tools."""

import json
from pathlib import Path

from langchain_core.tools import tool


DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_courses():
    """Load course records."""
    path = DATA_DIR / "courses.json"

    if not path.exists():
        return []

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


@tool
def lookup_course_fee(course_query: str) -> str:
    """Find course fees using course name or course ID."""

    query = course_query.strip().lower()

    if not query:
        return json.dumps({
            "success": False,
            "error": "Course query is required."
        })

    results = []

    for course in load_courses():
        if not course.get("is_active", False):
            continue

        searchable = (
            course.get("course_name", "") + " " +
            course.get("course_id", "") + " " +
            course.get("category", "")
        ).lower()

        if query in searchable:
            results.append({
                "course_id": course["course_id"],
                "course_name": course["course_name"],
                "duration_weeks": course["duration_weeks"],
                "fees_inr": course["fees_inr"]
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
    """

    name = student_name.strip()
    query = course_query.strip().lower()

    if not name or not query:
        return json.dumps({
            "success": False,
            "error": "Student name and course are required."
        })

    matches = [
        course for course in load_courses()
        if course.get("is_active", False)
        and (
            query in course.get("course_name", "").lower()
            or query == course.get("course_id", "").lower()
        )
    ]

    if not matches:
        return json.dumps({
            "success": False,
            "error": "Course not found."
        })

    course = matches[0]

    return json.dumps({
        "success": True,
        "student_name": name,
        "course_name": course["course_name"],
        "amount_inr": course["fees_inr"],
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
