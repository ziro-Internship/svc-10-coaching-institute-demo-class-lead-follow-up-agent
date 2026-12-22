
from typing import Literal

from pydantic import BaseModel, Field


class LeadIntent(BaseModel):
    """Structured representation of a student enquiry."""

    intent: Literal[
        "course_enquiry",
        "demo_booking",
        "fee_question",
        "follow_up",
        "human_support",
        "general"
    ] = Field(
        description="The main intent of the student enquiry."
    )

    student_name: str | None = Field(
        default=None,
        description="Student name if provided."
    )

    course_query: str | None = Field(
        default=None,
        description="Course the student is interested in."
    )

    preferred_date: str | None = Field(
        default=None,
        description="Preferred demo date in YYYY-MM-DD format."
    )

    requires_human: bool = Field(
        description="Whether a human counsellor is required."
    )

    missing_information: list[str] = Field(
        default_factory=list,
        description="Information still required from the student."
    )

    summary: str = Field(
        description="Short summary of the student enquiry."
    )
