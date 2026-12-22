
"""Coaching institute database lookup and course search tools."""

import json
from pathlib import Path

from langchain_core.tools import tool

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_records(filename: str) -> list:
    """Load records from a JSON dataset."""
    file_path = DATA_DIR / filename

    if not file_path.exists():
        return []

    try:
        records = json.loads(file_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []

    return records if isinstance(records, list) else []


@tool
def lookup_lead(query: str) -> str:
    """
    Search student leads using lead ID, student name,
    email, city, course name or lead status.
    Returns matching lead information as JSON.
    """
    query = query.strip().lower()

    if not query:
        return "[]"

    leads = load_records("leads.json")
    students = load_records("students.json")
    courses = load_records("courses.json")

    student_map = {
        student["student_id"]: student
        for student in students
    }

    course_map = {
        course["course_id"]: course
        for course in courses
    }

    results = []

    for lead in leads:
        student = student_map.get(lead["student_id"], {})
        course = course_map.get(lead["course_id"], {})

        searchable_text = " ".join([
            lead.get("lead_id", ""),
            student.get("full_name", ""),
            student.get("email", ""),
            student.get("city", ""),
            course.get("course_name", ""),
            lead.get("lead_status", ""),
            lead.get("interest_level", "")
        ]).lower()

        if query in searchable_text:
            results.append({
                "lead_id": lead["lead_id"],
                "student": student,
                "course": course,
                "lead_status": lead["lead_status"],
                "interest_level": lead["interest_level"],
                "lead_source": lead["lead_source"],
                "assigned_counsellor": lead["assigned_counsellor"]
            })

        if len(results) >= 10:
            break

    return json.dumps(results, ensure_ascii=False)


@tool
def search_courses(query: str) -> str:
    """
    Search active coaching institute courses by
    course name, category or description.
    Returns course details as JSON.
    """
    query = query.strip().lower()

    if not query:
        return "[]"

    courses = load_records("courses.json")
    results = []

    for course in courses:
        if not course.get("is_active", False):
            continue

        searchable_text = " ".join([
            course.get("course_name", ""),
            course.get("category", ""),
            course.get("description", "")
        ]).lower()

        if query in searchable_text:
            results.append(course)

        if len(results) >= 10:
            break

    return json.dumps(results, ensure_ascii=False)
