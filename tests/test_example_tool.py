
import json

import pytest
from pydantic import ValidationError

from app.tools import example_tool


def test_missing_sample_file(monkeypatch, tmp_path):
    monkeypatch.setattr(
        example_tool, "DATA_FILE",
        tmp_path / "missing.json"
    )

    assert example_tool._records() == []


def test_corrupted_sample_file(monkeypatch, tmp_path):
    file_path = tmp_path / "sample.json"

    file_path.write_text(
        "{invalid json",
        encoding="utf-8"
    )

    monkeypatch.setattr(
        example_tool, "DATA_FILE", file_path
    )

    assert example_tool._records() == []


def test_lookup_record_non_string_query():
    with pytest.raises(ValidationError):
        example_tool.lookup_record.invoke({
            "query": None
        })



def test_lookup_record_empty_query():
    result = example_tool.lookup_record.invoke({
        "query": " "
    })

    assert json.loads(result) == []
