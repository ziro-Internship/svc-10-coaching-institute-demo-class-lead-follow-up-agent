
import json

from app.tools.payment_tools import (
    lookup_course_fee,
    prepare_payment_request
)


def test_lookup_python_course_fee():
    result = json.loads(
        lookup_course_fee.invoke({
            "course_query": "Python"
        })
    )

    assert result["success"] is True
    assert len(result["courses"]) > 0
    assert result["courses"][0]["fees_inr"] == 15000


def test_payment_request():
    result = json.loads(
        prepare_payment_request.invoke({
            "student_name": "Rahul",
            "course_query": "Python Programming"
        })
    )

    assert result["success"] is True
    assert result["amount_inr"] == 15000
    assert result["payment_status"] == "not_initiated"


def test_unknown_course_payment():
    result = json.loads(
        prepare_payment_request.invoke({
            "student_name": "Rahul",
            "course_query": "UnknownCourse"
        })
    )

    assert result["success"] is False
