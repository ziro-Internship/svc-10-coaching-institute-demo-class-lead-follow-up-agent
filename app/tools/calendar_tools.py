
"""Demo calendar and booking tools."""

import json
from datetime import datetime, date, timezone
from pathlib import Path

from langchain_core.tools import tool


DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_data(filename):
    path = DATA_DIR / filename

    if not path.exists():
        return []

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def save_data(filename, records):
    path = DATA_DIR / filename
    path.write_text(
        json.dumps(records, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


@tool
def find_demo_sessions(
    course_query: str,
    date_from: str = ""
) -> str:
    """Find available future demo sessions for a course.

    date_from must use YYYY-MM-DD format when provided.
    """

    query = course_query.strip().lower()

    if not query:
        return json.dumps({
            "success": False,
            "error": "Course query is required."
        })

    if date_from:
        try:
            date.fromisoformat(date_from)
        except ValueError:
            return json.dumps({
                "success": False,
                "error": "Invalid date. Use YYYY-MM-DD."
            })

    courses = load_data("courses.json")
    sessions = load_data("demo_sessions.json")

    matching_courses = {
        course["course_id"]: course
        for course in courses
        if course.get("is_active", False)
        and (
            query in course.get("course_name", "").lower()
            or query == course.get("course_id", "").lower()
        )
    }

    results = []

    for session in sessions:
        course = matching_courses.get(session.get("course_id"))

        if not course:
            continue

        session_date = session.get("session_date", "")

        if session_date < date.today().isoformat():
            continue

        if date_from and session_date < date_from:
            continue

        capacity = int(session.get("capacity", 0))
        booked = int(session.get("booked_count", 0))

        if (
            session.get("session_status") == "scheduled"
            and booked < capacity
        ):
            results.append({
                "session_id": session["session_id"],
                "course_name": course["course_name"],
                "session_date": session_date,
                "start_time": session["start_time"],
                "end_time": session["end_time"],
                "instructor": session["instructor_name"],
                "available_seats": capacity - booked
            })

    return json.dumps({
        "success": True,
        "available_sessions": results
    }, ensure_ascii=False)


@tool
def book_demo_session(
    lead_id: str,
    student_id: str,
    session_id: str
) -> str:
    """Book a student into a demo session.

    This changes local demo data and requires human approval
    through the LangGraph approval workflow.
    """

    leads = load_data("leads.json")
    sessions = load_data("demo_sessions.json")
    bookings = load_data("demo_bookings.json")

    lead = next(
        (x for x in leads if x.get("lead_id") == lead_id),
        None
    )

    if not lead or lead.get("student_id") != student_id:
        return json.dumps({
            "success": False,
            "error": "Valid lead and student combination not found."
        })

    session = next(
        (x for x in sessions if x.get("session_id") == session_id),
        None
    )

    if not session:
        return json.dumps({
            "success": False,
            "error": "Demo session not found."
        })

    if lead.get("course_id") != session.get("course_id"):
        return json.dumps({
            "success": False,
            "error": "Lead course does not match demo session."
        })

    if session.get("session_status") != "scheduled":
        return json.dumps({
            "success": False,
            "error": "Session is not available."
        })

    if session.get("session_date", "") < date.today().isoformat():
        return json.dumps({
            "success": False,
            "error": "Cannot book a past session."
        })

    duplicate = any(
        booking.get("lead_id") == lead_id
        and booking.get("session_id") == session_id
        and booking.get("booking_status") == "confirmed"
        for booking in bookings
    )

    if duplicate:
        return json.dumps({
            "success": False,
            "error": "This lead already has a confirmed booking."
        })

    capacity = int(session.get("capacity", 0))
    booked = int(session.get("booked_count", 0))

    if booked >= capacity:
        return json.dumps({
            "success": False,
            "error": "Demo session is full."
        })

    booking_numbers = [
        int(x["booking_id"].replace("BOOK", ""))
        for x in bookings
        if x.get("booking_id", "").startswith("BOOK")
        and x["booking_id"].replace("BOOK", "").isdigit()
    ]

    next_id = max(booking_numbers, default=0) + 1
    booking_id = f"BOOK{next_id:04d}"

    booking = {
        "booking_id": booking_id,
        "student_id": student_id,
        "lead_id": lead_id,
        "session_id": session_id,
        "booking_status": "confirmed",
        "attendance_status": "pending",
        "booked_at": datetime.now(timezone.utc).isoformat()
    }

    bookings.append(booking)
    session["booked_count"] = booked + 1
    lead["lead_status"] = "demo_booked"

    save_data("demo_bookings.json", bookings)
    save_data("demo_sessions.json", sessions)
    save_data("leads.json", leads)

    return json.dumps({
        "success": True,
        "booking": booking,
        "message": "Demo session booked successfully."
    }, ensure_ascii=False)
