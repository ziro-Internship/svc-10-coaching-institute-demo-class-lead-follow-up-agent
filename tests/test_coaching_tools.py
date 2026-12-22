
import json

from app.tools.coaching_tools import (
    lookup_lead,
    search_courses
)


def test_lookup_lead_by_id():
    result = lookup_lead.invoke({
        "query": "LED0001"
    })

    data = json.loads(result)

    assert len(data) == 1
    assert data[0]["lead_id"] == "LED0001"
    assert "student" in data[0]
    assert "course" in data[0]


def test_lookup_lead_empty_query():
    result = lookup_lead.invoke({
        "query": " "
    })

    assert result == "[]"


def test_lookup_lead_unknown_query():
    result = lookup_lead.invoke({
        "query": "UNKNOWN999"
    })

    assert json.loads(result) == []


def test_search_python_course():
    result = search_courses.invoke({
        "query": "Python"
    })

    data = json.loads(result)

    assert len(data) > 0
    assert all(
        "python" in course["course_name"].lower()
        or "python" in course["description"].lower()
        for course in data
    )


def test_search_courses_empty_query():
    result = search_courses.invoke({
        "query": ""
    })

    assert result == "[]"


def test_search_courses_unknown_query():
    result = search_courses.invoke({
        "query": "UnknownCourse123"
    })

    assert json.loads(result) == []
