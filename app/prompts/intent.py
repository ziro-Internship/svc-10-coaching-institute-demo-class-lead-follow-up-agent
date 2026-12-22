
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from app.prompts.schemas import LeadIntent


# Pydantic structured output parser
parser = PydanticOutputParser(
    pydantic_object=LeadIntent
)


# Prompt for student enquiry classification
intent_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an expert coaching institute admissions assistant.

        Analyze the student's enquiry and identify their main intent.

        Classify the enquiry into one of these categories:
        - course_enquiry
        - demo_booking
        - fee_question
        - follow_up
        - human_support
        - general

        Extract only information explicitly provided by the student.

        Do not invent names, dates or course information.

        If fee negotiation or scholarship decisions are requested,
        set requires_human to true.

        Return the result in the required structured format.

        {format_instructions}
        """
    ),
    (
        "human",
        "Student enquiry: {message}"
    )
])


def classify_lead_intent(llm, message: str) -> LeadIntent:
    """Classify a student enquiry into structured data."""

    if not message.strip():
        raise ValueError("Student enquiry cannot be empty.")

    chain = intent_prompt | llm | parser

    return chain.invoke({
        "message": message,
        "format_instructions": parser.get_format_instructions()
    })
