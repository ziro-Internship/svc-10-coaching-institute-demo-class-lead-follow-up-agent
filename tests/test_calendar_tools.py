
import json
from datetime import date, timedelta

from app.tools import calendar_tools


def setup_calendar(monkeypatch, tmp_path):
    monkeypatch.setattr(
        calendar_tools, "DATA_DIR", tmp_path
    )

    tomorrow = (
        date.today() + timedelta(days=1)
    ).isoformat()

    datasets = {
        "courses.json": [{
            "course_id": "CRS001",
            "course_name": "Python Programming",
            "is_active": True
        }],
        "leads.json": [{
            "lead_id": "LED001",
            "student_id": "STU001",
            "course_id": "CRS001",
            "lead_status": "new"
        }],
        "demo_sessions.json": [{
            "session_id": "DEM001",
            "course_id": "CRS001",
            "session_date": tomorrow,
            "start_time": "10:00:00",
            "end_time": "11:00:00",
            "instructor_name": "Amit",
            "capacity": 10,
            "booked_count": 2,
            "session_status": "scheduled"
        }],
        "demo_bookings.json": []
    }

    for filename, data in datasets.items():
        (tmp_path / filename).write_text(
            json.dumps(data),
            encoding="utf-8"
        )


def test_find_available_sessions(monkeypatch, tmp_path):
    setup_calendar(monkeypatch, tmp_path)

    result = json.loads(
        calendar_tools.find_demo_sessions.invoke({
            "course_query": "Python"
        })
    )

    assert result["success"] is True
    assert len(result["available_sessions"]) == 1
    assert result["available_sessions"][0]["available_seats"] == 8


def test_book_demo_session(monkeypatch, tmp_path):
    setup_calendar(monkeypatch, tmp_path)

    result = json.loads(
        calendar_tools.book_demo_session.invoke({
            "lead_id": "LED001",
            "student_id": "STU001",
            "session_id": "DEM001"
        })
    )

    assert result["success"] is True
    assert result["booking"]["booking_id"] == "BOOK0001"

    sessions = json.loads(
        (tmp_path / "demo_sessions.json").read_text()
    )

    assert sessions[0]["booked_count"] == 3


def test_duplicate_booking_rejected(monkeypatch, tmp_path):
    setup_calendar(monkeypatch, tmp_path)

    args = {
        "lead_id": "LED001",
        "student_id": "STU001",
        "session_id": "DEM001"
    }

    first = json.loads(
        calendar_tools.book_demo_session.invoke(args)
    )

    second = json.loads(
        calendar_tools.book_demo_session.invoke(args)
    )

    assert first["success"] is True
    assert second["success"] is False


def test_wrong_course_booking_rejected(monkeypatch, tmp_path):
    setup_calendar(monkeypatch, tmp_path)

    result = json.loads(
        calendar_tools.book_demo_session.invoke({
            "lead_id": "LED001",
            "student_id": "STU001",
            "session_id": "UNKNOWN"
        })
    )

    assert result["success"] is False
