
"""Demo calendar and booking tools."""

import json
from datetime import datetime, date, timezone
from pathlib import Path

from langchain_core.tools import tool


DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_data(filename):
    """Load JSON data safely."""

    path = DATA_DIR / filename

    if not path.exists():
        return []

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []

    except (OSError, json.JSONDecodeError):
        return []


def save_data(filename, records):
    """Save JSON records safely."""

    path = DATA_DIR / filename

    path.write_text(
        json.dumps(records, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


def valid_identifier(value):
    """Check whether an identifier is valid text."""

    return (
        isinstance(value, str)
        and bool(value.strip())
        and len(value.strip()) <= 100
    )


def parse_session_date(value):
    """Parse a session date in YYYY-MM-DD format."""

    if not isinstance(value, str):
        return None

    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def valid_capacity(session):
    """Validate session capacity and booked count."""

    capacity = session.get("capacity")
    booked = session.get("booked_count", 0)

    if (
        isinstance(capacity, bool)
        or isinstance(booked, bool)
    ):
        return None

    try:
        capacity = int(capacity)
        booked = int(booked)
    except (TypeError, ValueError):
        return None

    if capacity <= 0 or booked < 0 or booked > capacity:
        return None

    return capacity, booked


@tool
def find_demo_sessions(
    course_query: str,
    date_from: str = ""
) -> str:
    """Find available future demo sessions for a course.

    date_from must use YYYY-MM-DD format when provided.
    """

    if (
        not isinstance(course_query, str)
        or not course_query.strip()
    ):
        return json.dumps({
            "success": False,
            "error": "Course query is required."
        })

    query = course_query.strip().lower()

    if not isinstance(date_from, str):
        return json.dumps({
            "success": False,
            "error": "Invalid date. Use YYYY-MM-DD."
        })

    start_date = None

    if date_from.strip():
        start_date = parse_session_date(date_from.strip())

        if start_date is None:
            return json.dumps({
                "success": False,
                "error": "Invalid date. Use YYYY-MM-DD."
            })

    courses = load_data("courses.json")
    sessions = load_data("demo_sessions.json")

    matching_courses = {
        course.get("course_id"): course
        for course in courses
        if isinstance(course, dict)
        and course.get("is_active", False)
        and (
            query in str(course.get("course_name", "")).lower()
            or query == str(course.get("course_id", "")).lower()
        )
        and course.get("course_id")
    }

    results = []
    today = date.today()

    for session in sessions:

        if not isinstance(session, dict):
            continue

        course = matching_courses.get(session.get("course_id"))

        if not course:
            continue

        session_date = parse_session_date(
            session.get("session_date")
        )

        if session_date is None:
            continue

        if session_date < today:
            continue

        if start_date and session_date < start_date:
            continue

        capacity_data = valid_capacity(session)

        if capacity_data is None:
            continue

        capacity, booked = capacity_data

        if session.get("session_status") != "scheduled":
            continue

        if booked >= capacity:
            continue

        results.append({
            "session_id": session.get("session_id"),
            "course_name": course.get("course_name"),
            "session_date": session_date.isoformat(),
            "start_time": session.get("start_time"),
            "end_time": session.get("end_time"),
            "instructor": session.get("instructor_name"),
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

    # Validate required identifiers.
    if not all(
        valid_identifier(value)
        for value in (lead_id, student_id, session_id)
    ):
        return json.dumps({
            "success": False,
            "error": (
                "Valid lead ID, student ID and session ID are required."
            )
        })

    lead_id = lead_id.strip()
    student_id = student_id.strip()
    session_id = session_id.strip()

    leads = load_data("leads.json")
    sessions = load_data("demo_sessions.json")
    bookings = load_data("demo_bookings.json")

    # Find and validate the lead.
    lead = next(
        (
            item for item in leads
            if isinstance(item, dict)
            and item.get("lead_id") == lead_id
        ),
        None
    )

    if not lead or lead.get("student_id") != student_id:
        return json.dumps({
            "success": False,
            "error": "Valid lead and student combination not found."
        })

    # Find the requested demo session.
    session = next(
        (
            item for item in sessions
            if isinstance(item, dict)
            and item.get("session_id") == session_id
        ),
        None
    )

    if not session:
        return json.dumps({
            "success": False,
            "error": "Demo session not found."
        })

    # Verify that the course matches the lead.
    if lead.get("course_id") != session.get("course_id"):
        return json.dumps({
            "success": False,
            "error": "Lead course does not match demo session."
        })

    # Verify session status.
    if session.get("session_status") != "scheduled":
        return json.dumps({
            "success": False,
            "error": "Session is not available."
        })

    # Validate the session date.
    session_date = parse_session_date(
        session.get("session_date")
    )

    if session_date is None:
        return json.dumps({
            "success": False,
            "error": "Session has an invalid date."
        })

    if session_date < date.today():
        return json.dumps({
            "success": False,
            "error": "Cannot book a past session."
        })

    # Prevent duplicate confirmed bookings.
    duplicate = any(
        isinstance(booking, dict)
        and booking.get("lead_id") == lead_id
        and booking.get("session_id") == session_id
        and booking.get("booking_status") == "confirmed"
        for booking in bookings
    )

    if duplicate:
        return json.dumps({
            "success": False,
            "error": "This lead already has a confirmed booking."
        })

    # Validate available capacity.
    capacity_data = valid_capacity(session)

    if capacity_data is None:
        return json.dumps({
            "success": False,
            "error": "Invalid session capacity information."
        })

    capacity, booked = capacity_data

    if booked >= capacity:
        return json.dumps({
            "success": False,
            "error": "Demo session is full."
        })

    # Generate a new booking ID.
    booking_numbers = []

    for item in bookings:

        if not isinstance(item, dict):
            continue

        booking_id = item.get("booking_id", "")

        if (
            isinstance(booking_id, str)
            and booking_id.startswith("BOOK")
            and booking_id.replace("BOOK", "").isdigit()
        ):
            booking_numbers.append(
                int(booking_id.replace("BOOK", ""))
            )

    next_id = max(booking_numbers, default=0) + 1
    booking_id = f"BOOK{next_id:04d}"

    # Prepare the booking record.
    booking = {
        "booking_id": booking_id,
        "student_id": student_id,
        "lead_id": lead_id,
        "session_id": session_id,
        "booking_status": "confirmed",
        "attendance_status": "pending",
        "booked_at": datetime.now(timezone.utc).isoformat()
    }

    # Update local records.
    bookings.append(booking)
    session["booked_count"] = booked + 1
    lead["lead_status"] = "demo_booked"

    # Save updated records.
    try:
        save_data("demo_bookings.json", bookings)
        save_data("demo_sessions.json", sessions)
        save_data("leads.json", leads)

    except OSError:
        return json.dumps({
            "success": False,
            "error": "Unable to save booking. Please try again."
        })

    return json.dumps({
        "success": True,
        "booking": booking,
        "message": "Demo session booked successfully."
    }, ensure_ascii=False)
