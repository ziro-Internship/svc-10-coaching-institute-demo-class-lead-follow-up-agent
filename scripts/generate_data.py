"""Generate linked, deterministic synthetic datasets for the coaching institute agent.

Default mode is fully offline. Add --use-llm and configure LLM_MODEL plus the
provider API key to generate additional contextual conversation templates.
Never use real student or customer data.
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Any

from faker import Faker

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CITIES = [
    "Hyderabad", "Bengaluru", "Chennai", "Pune", "Mumbai",
    "Vijayawada", "Visakhapatnam", "Warangal", "Guntur", "Kochi",
]
COURSE_CATALOG = [
    ("Python Programming", "Programming", 12, 15000, "Beginner-friendly Python, problem solving and practical projects."),
    ("Data Analytics", "Analytics", 16, 22000, "Excel, SQL, Python and dashboard-based analytics projects."),
    ("Full Stack Development", "Development", 24, 35000, "Frontend, backend, databases and deployment fundamentals."),
    ("Java Programming", "Programming", 14, 18000, "Core Java, object-oriented programming and coding practice."),
    ("Machine Learning", "AI and ML", 20, 32000, "Supervised learning, model evaluation and applied projects."),
    ("Web Development", "Development", 16, 24000, "HTML, CSS, JavaScript and responsive website development."),
    ("Tally with GST", "Commerce", 8, 9000, "Accounting fundamentals, Tally workflows and GST practice."),
    ("Banking Exam Preparation", "Competitive Exams", 24, 12000, "Quantitative aptitude, reasoning, English and mock tests."),
    ("NEET Foundation", "Competitive Exams", 36, 28000, "Concept-focused biology, chemistry and physics preparation."),
    ("Digital Marketing", "Marketing", 10, 16000, "SEO, social media, paid campaigns and campaign analytics."),
]
LEAD_STATUSES = ["new", "contacted", "demo_booked", "demo_attended", "interested", "enrolled", "dropped"]
INTEREST_LEVELS = ["low", "medium", "high"]
LEAD_SOURCES = ["Website", "Google Ads", "Instagram", "Facebook", "Referral", "Walk-in", "WhatsApp"]
COUNSELLORS = ["COUN001", "COUN002", "COUN003", "COUN004", "COUN005"]
CHANNELS = ["website", "whatsapp", "email"]
FOLLOWUP_TYPES = ["initial_followup", "demo_reminder", "post_demo_followup", "course_information", "enrolment_check_in"]

def iso_dt(value: datetime) -> str:
    return value.replace(microsecond=0).isoformat()

def try_llm_templates(course_names: list[str]) -> tuple[list[str] | None, str | None]:
    """Return optional LLM-written message templates and model name."""
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
        import os
        model_name = os.getenv("LLM_MODEL", "").strip()
        if not model_name:
            return None, None
        from langchain.chat_models import init_chat_model
        model = init_chat_model(model_name, temperature=0.7)
        prompt = (
            "Create exactly 12 short, polite, natural Indian-English sample chat messages "
            "for a fictional coaching institute admissions assistant. Mix student questions "
            "and assistant replies about these courses: " + ", ".join(course_names) +
            ". Do not include personal data, phone numbers, email addresses, promises, "
            "unverified discounts, or invented class availability. Return only a JSON array "
            "of 12 strings."
        )
        response = model.invoke(prompt)
        content = response.content if isinstance(response.content, str) else str(response.content)
        start, end = content.find("["), content.rfind("]")
        parsed = json.loads(content[start:end + 1])
        if not isinstance(parsed, list) or len(parsed) < 6 or not all(isinstance(x, str) for x in parsed):
            raise ValueError("LLM response was not a valid list of message strings")
        return parsed[:12], model_name
    except Exception as exc:
        print(f"LLM generation unavailable; using safe templates instead ({type(exc).__name__}: {exc})")
        return None, None

LAST_LLM_MODEL: str | None = None


def make_datasets(rows: int = 200, seed: int = 42, as_of: date | None = None,
                  use_llm: bool = False) -> dict[str, list[dict[str, Any]]]:
    global LAST_LLM_MODEL
    if rows < 1:
        raise ValueError("--rows must be at least 1")
    as_of = as_of or date.today()
    Faker.seed(seed)
    rng = random.Random(seed)
    fake = Faker("en_IN")
    fake.seed_instance(seed)

    students = []
    for i in range(1, rows + 1):
        students.append({
            "student_id": f"STU{i:04d}",
            "full_name": fake.name(),
            "email": f"student{i:04d}@example.test",
            "phone": f"+91-00000-{i:05d}",
            "city": rng.choice(CITIES),
            "created_at": iso_dt(datetime.combine(as_of - timedelta(days=rng.randint(0, 120)),
                                                  time(rng.randint(8, 19), rng.choice([0, 15, 30, 45])))),
        })

    courses = [
        {"course_id": f"CRS{i:03d}", "course_name": name, "category": category,
         "duration_weeks": duration, "fees_inr": fees, "description": description,
         "is_active": True}
        for i, (name, category, duration, fees, description) in enumerate(COURSE_CATALOG, 1)
    ]

    # Create 30 sessions (three per course), all with a known capacity.
    demo_sessions = []
    for course_idx, course in enumerate(courses, 1):
        for slot in range(1, 4):
            session_num = (course_idx - 1) * 3 + slot
            session_date = as_of + timedelta(days=slot * 3 + (course_idx % 3))
            start_hour = [10, 14, 16][slot - 1]
            demo_sessions.append({
                "session_id": f"DEM{session_num:03d}",
                "course_id": course["course_id"],
                "session_date": session_date.isoformat(),
                "start_time": f"{start_hour:02d}:00:00",
                "end_time": f"{start_hour + 1:02d}:00:00",
                "instructor_name": fake.name(),
                "capacity": 20,
                "booked_count": 0,
                "session_status": "scheduled",
            })

    leads = []
    lead_count = max(rows, int(round(rows * 1.5)))
    for i in range(1, lead_count + 1):
        student = rng.choice(students)
        course = rng.choice(courses)
        created = datetime.combine(as_of - timedelta(days=rng.randint(0, 45)),
                                   time(rng.randint(8, 19), rng.choice([0, 15, 30, 45])))
        status = rng.choices(LEAD_STATUSES, weights=[20, 20, 18, 12, 12, 8, 10], k=1)[0]
        leads.append({
            "lead_id": f"LED{i:04d}",
            "student_id": student["student_id"],
            "course_id": course["course_id"],
            "lead_source": rng.choice(LEAD_SOURCES),
            "lead_status": status,
            "interest_level": rng.choices(INTEREST_LEVELS, weights=[20, 45, 35], k=1)[0],
            "assigned_counsellor": rng.choice(COUNSELLORS),
            "created_at": iso_dt(created),
            "updated_at": iso_dt(created + timedelta(hours=rng.randint(1, 72))),
        })

    # Create up to 150 bookings, never exceeding any session's capacity.
    booking_count = min(150, len(leads), len(demo_sessions) * 5)
    chosen_leads = rng.sample(leads, booking_count)
    demo_bookings = []
    session_usage: Counter[str] = Counter()
    session_by_course: dict[str, list[dict[str, Any]]] = {}
    for session in demo_sessions:
        session_by_course.setdefault(session["course_id"], []).append(session)
    for i, lead in enumerate(chosen_leads, 1):
        candidates = [s for s in session_by_course[lead["course_id"]] if session_usage[s["session_id"]] < s["capacity"]]
        if not candidates:
            candidates = [s for s in demo_sessions if session_usage[s["session_id"]] < s["capacity"]]
        session = rng.choice(candidates)
        session_usage[session["session_id"]] += 1
        status = "confirmed" if rng.random() < 0.92 else "cancelled"
        attendance = "pending" if status == "confirmed" else "absent"
        if status == "confirmed" and date.fromisoformat(session["session_date"]) < as_of:
            attendance = rng.choice(["attended", "absent"])
        demo_bookings.append({
            "booking_id": f"BOOK{i:04d}",
            "student_id": lead["student_id"],
            "lead_id": lead["lead_id"],
            "session_id": session["session_id"],
            "booking_status": status,
            "attendance_status": attendance,
            "booked_at": iso_dt(datetime.combine(as_of - timedelta(days=rng.randint(0, 5)), time(9, 30))),
        })
    for session in demo_sessions:
        session["booked_count"] = sum(
            1 for booking in demo_bookings
            if booking["session_id"] == session["session_id"] and booking["booking_status"] == "confirmed"
        )

    follow_ups = []
    for i in range(1, max(1, lead_count) + 1):
        lead = leads[(i - 1) % len(leads)]
        scheduled = datetime.combine(as_of + timedelta(days=rng.randint(-10, 14)),
                                    time(rng.randint(9, 18), rng.choice([0, 30])))
        status = "completed" if scheduled.date() < as_of and rng.random() < 0.75 else "pending"
        if status == "completed":
            completed = iso_dt(scheduled + timedelta(minutes=rng.randint(5, 120)))
        else:
            completed = None
        course_name = next(c["course_name"] for c in courses if c["course_id"] == lead["course_id"])
        follow_ups.append({
            "followup_id": f"FUP{i:04d}",
            "lead_id": lead["lead_id"],
            "followup_type": rng.choice(FOLLOWUP_TYPES),
            "scheduled_at": iso_dt(scheduled),
            "followup_status": status,
            "message": f"Follow up with the student about {course_name} enquiry and next steps.",
            "completed_at": completed,
        })

    llm_templates, llm_model = try_llm_templates([c["course_name"] for c in courses]) if use_llm else (None, None)
    LAST_LLM_MODEL = llm_model
    message_templates = llm_templates or [
        "Hi, I would like to know more about the {course} course.",
        "Could you share the duration and topics covered in {course}?",
        "Is there a demo class available for {course}?",
        "Please tell me the course fee for {course}.",
        "I am interested in {course}. What are the next steps?",
        "Thanks for the information. I will check my schedule.",
        "The {course} course runs for {weeks} weeks. Would you like help checking demo sessions?",
        "I can help with course details and demo booking. Which timing works for you?",
        "Would you prefer a weekday or weekend demo session?",
        "I have shared your question with an admissions counsellor for confirmation.",
        "Your demo request has been recorded. The team will confirm the available slot.",
        "Would you like a counsellor to explain the course and admission process?",
    ]
    conversations = []
    for i in range(1, 501):
        lead = rng.choice(leads)
        student = next(s for s in students if s["student_id"] == lead["student_id"])
        course = next(c for c in courses if c["course_id"] == lead["course_id"])
        sender = rng.choices(["student", "agent", "counsellor"], weights=[45, 45, 10], k=1)[0]
        template = rng.choice(message_templates)
        if "{course}" in template or "{weeks}" in template:
            message = template.format(course=course["course_name"], weeks=course["duration_weeks"])
        else:
            message = template
        created = datetime.combine(as_of - timedelta(days=rng.randint(0, 30)),
                                   time(rng.randint(8, 20), rng.choice([0, 10, 20, 30, 40, 50])))
        conversations.append({
            "conversation_id": f"CONV{i:04d}",
            "student_id": student["student_id"],
            "lead_id": lead["lead_id"],
            "sender_type": sender,
            "message_text": message,
            "channel": rng.choice(CHANNELS),
            "created_at": iso_dt(created),
        })

    return {
        "students": students,
        "courses": courses,
        "leads": leads,
        "demo_sessions": demo_sessions,
        "demo_bookings": demo_bookings,
        "follow_ups": follow_ups,
        "conversations": conversations,
    }

def validate(datasets: dict[str, list[dict[str, Any]]]) -> None:
    students = {row["student_id"] for row in datasets["students"]}
    courses = {row["course_id"] for row in datasets["courses"]}
    leads = {row["lead_id"]: row for row in datasets["leads"]}
    sessions = {row["session_id"]: row for row in datasets["demo_sessions"]}
    assert len(students) == len(datasets["students"]), "Duplicate student IDs"
    assert len(courses) == len(datasets["courses"]), "Duplicate course IDs"
    assert all(row["student_id"] in students and row["course_id"] in courses for row in leads.values())
    assert all(row["lead_id"] in leads and row["student_id"] in students and row["session_id"] in sessions
               for row in datasets["demo_bookings"])
    assert all(row["lead_id"] in leads for row in datasets["follow_ups"])
    assert all(row["lead_id"] in leads and row["student_id"] in students for row in datasets["conversations"])
    for session in sessions.values():
        actual = sum(1 for booking in datasets["demo_bookings"]
                     if booking["session_id"] == session["session_id"] and booking["booking_status"] == "confirmed")
        assert actual == session["booked_count"], f"Incorrect booked_count for {session['session_id']}"
        assert actual <= session["capacity"], f"Capacity exceeded for {session['session_id']}"

def write_outputs(datasets: dict[str, list[dict[str, Any]]], seed: int, as_of: date,
                  llm_model: str | None) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for name, records in datasets.items():
        path = DATA_DIR / f"{name}.json"
        path.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    counts = {name: len(records) for name, records in datasets.items()}
    card = f"""# Data Card — Coaching Institute Lead Follow-up Agent

## Purpose
Synthetic development and evaluation data for a coaching institute admissions assistant. It represents the student journey from course enquiry through demo booking, follow-up, conversation, and possible enrolment.

## Generation method
- Generator: `scripts/generate_data.py`
- Faker locale: `en_IN`
- Random seed: `{seed}`
- Reference date: `{as_of.isoformat()}`
- Structured identities, dates, and records: Python Faker plus seeded Python `random`.
- Conversation text: {"LLM-generated starter templates using `" + llm_model + "`" if llm_model else "curated, course-aware templates (LLM mode is available with `--use-llm` and configured `LLM_MODEL`; it was not enabled for this generated snapshot)."}
- All records are fictional. Email addresses use the reserved `.test` domain and phone values use an intentionally invalid `00000` block.

## Files and row counts
| File | Rows |
|---|---:|
""" + "\n".join(f"| `data/{name}.json` | {count} |" for name, count in counts.items()) + """

## Schema and relationships
The seven datasets follow `DATA_SCHEMA.md`. IDs are stable within a generated snapshot. Leads reference students and courses; bookings reference students, leads, and demo sessions; follow-ups reference leads; conversations reference students and leads. Demo-session `booked_count` is calculated from confirmed bookings and is checked against capacity.

## Intended uses
- Develop and test enquiry lookup and lead qualification.
- Test course-information responses.
- Test demo-session availability and booking flows.
- Test follow-up scheduling and conversation-history retrieval.
- Exercise data validation and referential-integrity checks.

## Limitations and known gaps
- This is not production or real institute data.
- Course catalogue, prices, counsellor IDs, cities, and session schedules are illustrative.
- Student intent, lead status, and message sequences are randomly sampled and are not behaviourally calibrated.
- Conversations are isolated sample messages, not complete chronological dialogues.
- No real WhatsApp, email, calendar, CRM, payment, or admission-system integration is represented.
- LLM-generated templates, when enabled, require human review; the model may produce unsuitable or inaccurate text.
- Do not use these records to estimate actual conversion rates or student demand.

## Privacy and safety
No real student data is included. Do not replace these fixtures with identifiable student data. Never send generated messages to real recipients; all channels are simulation labels only.

## Reproducibility
Run `python scripts/generate_data.py --rows 200 --seed 42`. Use `--use-llm` only after configuring `LLM_MODEL`, its provider package, and API key in the local `.env` file. The `.env` file must never be committed.
"""
    (ROOT / "DATA_CARD.md").write_text(card, encoding="utf-8")

def main() -> None:
    parser = argparse.ArgumentParser(description="Generate linked synthetic coaching institute datasets.")
    parser.add_argument("--rows", type=int, default=200, help="number of students (leads are about 1.5x this)")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    parser.add_argument("--use-llm", action="store_true", help="use configured LangChain LLM for message templates")
    args = parser.parse_args()
    datasets = make_datasets(args.rows, args.seed, args.as_of, args.use_llm)
    validate(datasets)
    # The card records the actual LLM model only when LLM generation succeeded.
    write_outputs(datasets, args.seed, args.as_of, LAST_LLM_MODEL)
    print("Synthetic data generated and validated:")
    for name, records in datasets.items():
        print(f"  {name}: {len(records)} rows")
    print(f"Output directory: {DATA_DIR}")

if __name__ == "__main__":
    main()
