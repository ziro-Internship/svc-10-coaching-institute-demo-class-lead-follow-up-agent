
from app.tools import document_tools


def test_search_project_documents(monkeypatch, tmp_path):
    monkeypatch.setattr(
        document_tools, "PROJECT_ROOT", tmp_path
    )

    (tmp_path / "DATA_SCHEMA.md").write_text(
        "# Courses\nCourse information and fees.",
        encoding="utf-8"
    )

    result = document_tools.search_project_documents.invoke({
        "query": "courses"
    })

    assert "DATA_SCHEMA.md" in result
    assert "Courses" in result


def test_empty_document_query():
    result = document_tools.search_project_documents.invoke({
        "query": ""
    })

    assert "query" in result.lower()


def test_unknown_document_query(monkeypatch, tmp_path):
    monkeypatch.setattr(
        document_tools, "PROJECT_ROOT", tmp_path
    )

    (tmp_path / "README.md").write_text(
        "Coaching institute agent",
        encoding="utf-8"
    )

    result = document_tools.search_project_documents.invoke({
        "query": "somethingnotfound123"
    })

    assert "No relevant" in result
