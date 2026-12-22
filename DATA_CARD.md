# Data Card — Coaching Institute Lead Follow-up Agent

## Purpose
Synthetic development and evaluation data for a coaching institute admissions assistant. It represents the student journey from course enquiry through demo booking, follow-up, conversation, and possible enrolment.

## Generation method
- Generator: `scripts/generate_data.py`
- Faker locale: `en_IN`
- Random seed: `42`
- Reference date: `2026-12-17`
- Structured identities, dates, and records: Python Faker plus seeded Python `random`.
- Conversation text: curated, course-aware templates (LLM mode is available with `--use-llm` and configured `LLM_MODEL`; it was not enabled for this generated snapshot).
- All records are fictional. Email addresses use the reserved `.test` domain and phone values use an intentionally invalid `00000` block.

## Files and row counts
| File | Rows |
|---|---:|
| `data/students.json` | 200 |
| `data/courses.json` | 10 |
| `data/leads.json` | 300 |
| `data/demo_sessions.json` | 30 |
| `data/demo_bookings.json` | 150 |
| `data/follow_ups.json` | 300 |
| `data/conversations.json` | 500 |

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
