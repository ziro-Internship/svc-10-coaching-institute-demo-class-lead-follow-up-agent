
import json

import pytest
from pydantic import ValidationError

from app.tools.communication_tools import draft_followup_message


def test_draft_initial_enquiry():
    result = json.loads(
        draft_followup_message.invoke({
            "student_name": "Rahul",
            "course_name": "Python Programming",
            "message_type": "initial_enquiry"
        })
    )

    assert result["success"] is True
    assert "Rahul" in result["message"]
    assert "Python Programming" in result["message"]
    assert result["sent"] is False


def test_draft_demo_reminder():
    result = json.loads(
        draft_followup_message.invoke({
            "student_name": "Priya",
            "course_name": "Data Analytics",
            "message_type": "demo_reminder"
        })
    )

    assert result["success"] is True
    assert "reminder" in result["message"].lower()


def test_invalid_message_type():
    result = json.loads(
        draft_followup_message.invoke({
            "student_name": "Rahul",
            "course_name": "Python",
            "message_type": "invalid"
        })
    )

    assert result["success"] is False


def test_empty_student_name():
    result = json.loads(
        draft_followup_message.invoke({
            "student_name": " ",
            "course_name": "Python",
            "message_type": "initial_enquiry"
        })
    )

    assert result["success"] is False


def test_non_string_student_name():
    with pytest.raises(ValidationError):
        draft_followup_message.invoke({
            "student_name": None,
            "course_name": "Python",
            "message_type": "initial_enquiry"
        })



def test_long_student_name():
    result = json.loads(
        draft_followup_message.invoke({
            "student_name": "A" * 101,
            "course_name": "Python",
            "message_type": "initial_enquiry"
        })
    )

    assert result["success"] is False


def test_empty_course_name():
    result = json.loads(
        draft_followup_message.invoke({
            "student_name": "Rahul",
            "course_name": "",
            "message_type": "initial_enquiry"
        })
    )

    assert result["success"] is False

