
"""Coaching institute database lookup and course search tools."""

import json
from pathlib import Path

from langchain_core.tools import tool

DATA_DIR = Path(__file__).resolve().parents[2] / "data"


def load_records(filename: str) -> list:
    """Safely load valid dictionary records from a JSON dataset."""

    file_path = DATA_DIR / filename

    try:
        records = json.loads(
            file_path.read_text(encoding="utf-8")
        )
    except (FileNotFoundError, OSError, json.JSONDecodeError):
        return []

    if not isinstance(records, list):
        return []

    return [
        record for record in records
        if isinstance(record, dict)
    ]


def valid_query(query):
    """Validate and normalize search queries."""

    if not isinstance(query, str):
        return None

    query = query.strip().lower()

    if not query or len(query) > 200:
        return None

    return query


@tool
def lookup_lead(query: str) -> str:
    """Search student leads using ID, name, email, city or course."""

    query = valid_query(query)

    if query is None:
        return "[]"

    leads = load_records("leads.json")
    students = load_records("students.json")
    courses = load_records("courses.json")

    student_map = {
        student.get("student_id"): student
        for student in students
        if student.get("student_id")
    }

    course_map = {
        course.get("course_id"): course
        for course in courses
        if course.get("course_id")
    }

    results = []

    for lead in leads:

        student = student_map.get(
            lead.get("student_id"), {}
        )

        course = course_map.get(
            lead.get("course_id"), {}
        )

        searchable_text = " ".join(
            str(value)
            for value in [
                lead.get("lead_id", ""),
                student.get("full_name", ""),
                student.get("email", ""),
                student.get("city", ""),
                course.get("course_name", ""),
                lead.get("lead_status", ""),
                lead.get("interest_level", "")
            ]
        ).lower()

        if query in searchable_text:

            results.append({
                "lead_id": lead.get("lead_id"),
                "student": student,
                "course": course,
                "lead_status": lead.get("lead_status"),
                "interest_level": lead.get("interest_level"),
                "lead_source": lead.get("lead_source"),
                "assigned_counsellor": lead.get(
                    "assigned_counsellor"
                )
            })

        if len(results) >= 10:
            break

    return json.dumps(results, ensure_ascii=False)


@tool
def search_courses(query: str) -> str:
    """Search active coaching institute courses."""

    query = valid_query(query)

    if query is None:
        return "[]"

    courses = load_records("courses.json")
    results = []

    for course in courses:

        if not course.get("is_active", False):
            continue

        searchable_text = " ".join(
            str(value)
            for value in [
                course.get("course_name", ""),
                course.get("category", ""),
                course.get("description", "")
            ]
        ).lower()

        if query in searchable_text:
            results.append(course)

        if len(results) >= 10:
            break

    return json.dumps(results, ensure_ascii=False)
