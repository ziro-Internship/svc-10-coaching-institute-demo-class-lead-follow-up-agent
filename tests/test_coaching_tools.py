
import json

import pytest
from pydantic import ValidationError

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



def test_lookup_lead_non_string_query():
    with pytest.raises(ValidationError):
        lookup_lead.invoke({
            "query": None
        })


def test_search_courses_non_string_query():
    with pytest.raises(ValidationError):
        search_courses.invoke({
            "query": None
        })

def test_load_records_missing_file(monkeypatch, tmp_path):
    from app.tools import coaching_tools

    monkeypatch.setattr(
        coaching_tools, "DATA_DIR", tmp_path
    )

    assert coaching_tools.load_records("missing.json") == []


def test_load_records_corrupted_json(monkeypatch, tmp_path):
    from app.tools import coaching_tools

    monkeypatch.setattr(
        coaching_tools, "DATA_DIR", tmp_path
    )

    (tmp_path / "broken.json").write_text(
        "{invalid json",
        encoding="utf-8"
    )

    assert coaching_tools.load_records("broken.json") == []


def test_load_records_ignores_invalid_records(monkeypatch, tmp_path):
    from app.tools import coaching_tools

    monkeypatch.setattr(
        coaching_tools, "DATA_DIR", tmp_path
    )

    (tmp_path / "sample.json").write_text(
        '[{"name":"Rahul"}, null, 123]',
        encoding="utf-8"
    )

    result = coaching_tools.load_records("sample.json")

    assert result == [{"name": "Rahul"}]

