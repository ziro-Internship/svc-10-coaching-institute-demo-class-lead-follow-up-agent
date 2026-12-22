"""Tests for the Day 4 synthetic coaching institute data generator."""
from datetime import date
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = runpy.run_path(str(ROOT / "scripts" / "generate_data.py"))
make_datasets = MODULE["make_datasets"]
validate = MODULE["validate"]


def test_generator_creates_all_seven_schema_datasets():
    datasets = make_datasets(rows=20, seed=7, as_of=date(2026, 12, 17))
    assert set(datasets) == {
        "students", "courses", "leads", "demo_sessions",
        "demo_bookings", "follow_ups", "conversations",
    }
    assert len(datasets["students"]) == 20
    assert len(datasets["courses"]) == 10
    assert len(datasets["leads"]) == 30
    assert len(datasets["demo_sessions"]) == 30
    assert len(datasets["demo_bookings"]) == 30
    assert len(datasets["follow_ups"]) == 30
    assert len(datasets["conversations"]) == 500


def test_generated_data_has_valid_relationships_and_capacity():
    datasets = make_datasets(rows=25, seed=42, as_of=date(2026, 12, 17))
    validate(datasets)
    students = {row["student_id"] for row in datasets["students"]}
    leads = {row["lead_id"] for row in datasets["leads"]}
    assert all(row["student_id"] in students for row in datasets["leads"])
    assert all(row["lead_id"] in leads for row in datasets["follow_ups"])
    assert all(row["lead_id"] in leads for row in datasets["conversations"])


def test_generated_contact_details_are_reserved_synthetic_values():
    datasets = make_datasets(rows=10, seed=42, as_of=date(2026, 12, 17))
    assert all(row["email"].endswith("@example.test") for row in datasets["students"])
    assert all("00000" in row["phone"] for row in datasets["students"])
