# Data Schema – Coaching Institute Demo Class Lead Follow-up Agent

## 1. Overview

This document defines the synthetic data schema for the Coaching Institute Demo Class Lead Follow-up Agent.

The database is designed to manage student enquiries, course information, demo-class scheduling, bookings, follow-up activities, and student-agent conversations.

All sample records in this document are fictional and created only for development and testing.

## 2. Database Tables

The proposed database contains seven main tables:

1. students
2. courses
3. leads
4. demo_sessions
5. demo_bookings
6. follow_ups
7. conversations

---

## 3. Table: students

Stores basic information about students who enquire about coaching institute courses.

| Field | Type | Example | Notes |
|---|---|---|---|
| student_id | TEXT | STU001 | Primary Key |
| full_name | TEXT | Rahul Sharma | Fictional student name |
| email | TEXT | rahul@example.com | Student email |
| phone | TEXT | 9000000001 | Synthetic phone number |
| city | TEXT | Hyderabad | Student city |
| created_at | TIMESTAMP | 2026-12-15 10:30:00 | Record creation time |

### Sample Rows

| student_id | full_name | email | phone | city |
|---|---|---|---|---|
| STU001 | Rahul Sharma | rahul@example.com | 9000000001 | Hyderabad |
| STU002 | Priya Reddy | priya@example.com | 9000000002 | Bengaluru |
| STU003 | Arjun Kumar | arjun@example.com | 9000000003 | Chennai |

---

## 4. Table: courses

Stores information about courses offered by the coaching institute.

| Field | Type | Example | Notes |
|---|---|---|---|
| course_id | TEXT | CRS001 | Primary Key |
| course_name | TEXT | Python Programming | Course name |
| category | TEXT | Programming | Course category |
| duration_weeks | INTEGER | 12 | Duration in weeks |
| fees_inr | INTEGER | 15000 | Course fee in INR |
| description | TEXT | Beginner Python course | Course description |
| is_active | BOOLEAN | TRUE | Course availability |

### Sample Rows

| course_id | course_name | category | duration_weeks | fees_inr |
|---|---|---|---:|---:|
| CRS001 | Python Programming | Programming | 12 | 15000 |
| CRS002 | Data Analytics | Analytics | 16 | 22000 |
| CRS003 | Full Stack Development | Development | 24 | 35000 |

---

## 5. Table: leads

Tracks student enquiries and their current admission journey.

| Field | Type | Example | Notes |
|---|---|---|---|
| lead_id | TEXT | LED001 | Primary Key |
| student_id | TEXT | STU001 | Foreign Key → students.student_id |
| course_id | TEXT | CRS001 | Foreign Key → courses.course_id |
| lead_source | TEXT | Website | Enquiry source |
| lead_status | TEXT | new | Current lead status |
| interest_level | TEXT | high | Student interest |
| assigned_counsellor | TEXT | COUN001 | Assigned counsellor ID |
| created_at | TIMESTAMP | 2026-12-15 11:00:00 | Enquiry creation time |
| updated_at | TIMESTAMP | 2026-12-15 11:30:00 | Last update time |

Allowed lead_status values:

- new
- contacted
- demo_booked
- demo_attended
- interested
- enrolled
- dropped

Allowed interest_level values:

- low
- medium
- high

### Sample Rows

| lead_id | student_id | course_id | lead_source | lead_status | interest_level |
|---|---|---|---|---|---|
| LED001 | STU001 | CRS001 | Website | demo_booked | high |
| LED002 | STU002 | CRS002 | Advertisement | new | medium |
| LED003 | STU003 | CRS003 | Referral | contacted | high |

---

## 6. Table: demo_sessions

Stores available demo-class sessions conducted by the coaching institute.

| Field | Type | Example | Notes |
|---|---|---|---|
| session_id | TEXT | DEM001 | Primary Key |
| course_id | TEXT | CRS001 | Foreign Key → courses.course_id |
| session_date | DATE | 2026-12-18 | Demo date |
| start_time | TIME | 10:00:00 | Starting time |
| end_time | TIME | 11:00:00 | Ending time |
| instructor_name | TEXT | Amit Kumar | Fictional instructor |
| capacity | INTEGER | 20 | Maximum students |
| booked_count | INTEGER | 5 | Current bookings |
| session_status | TEXT | scheduled | Session status |

### Sample Rows

| session_id | course_id | session_date | start_time | end_time | capacity | booked_count |
|---|---|---|---|---|---:|---:|
| DEM001 | CRS001 | 2026-12-18 | 10:00:00 | 11:00:00 | 20 | 5 |
| DEM002 | CRS002 | 2026-12-18 | 14:00:00 | 15:00:00 | 15 | 3 |
| DEM003 | CRS003 | 2026-12-19 | 11:00:00 | 12:00:00 | 25 | 8 |

---

## 7. Table: demo_bookings

Stores demo-class bookings made by students.

| Field | Type | Example | Notes |
|---|---|---|---|
| booking_id | TEXT | BOOK001 | Primary Key |
| student_id | TEXT | STU001 | Foreign Key → students.student_id |
| lead_id | TEXT | LED001 | Foreign Key → leads.lead_id |
| session_id | TEXT | DEM001 | Foreign Key → demo_sessions.session_id |
| booking_status | TEXT | confirmed | Booking status |
| attendance_status | TEXT | pending | Attendance status |
| booked_at | TIMESTAMP | 2026-12-15 11:15:00 | Booking creation time |

Allowed booking_status values:

- confirmed
- cancelled
- rescheduled

Allowed attendance_status values:

- pending
- attended
- absent

### Sample Rows

| booking_id | student_id | lead_id | session_id | booking_status | attendance_status |
|---|---|---|---|---|---|
| BOOK001 | STU001 | LED001 | DEM001 | confirmed | pending |
| BOOK002 | STU002 | LED002 | DEM002 | confirmed | pending |
| BOOK003 | STU003 | LED003 | DEM003 | confirmed | attended |

---

## 8. Table: follow_ups

Tracks follow-up activities and reminders for prospective students.

| Field | Type | Example | Notes |
|---|---|---|---|
| followup_id | TEXT | FUP001 | Primary Key |
| lead_id | TEXT | LED001 | Foreign Key → leads.lead_id |
| followup_type | TEXT | demo_reminder | Follow-up category |
| scheduled_at | TIMESTAMP | 2026-12-17 10:00:00 | Scheduled time |
| followup_status | TEXT | pending | Current status |
| message | TEXT | Reminder for your demo class | Message content |
| completed_at | TIMESTAMP | NULL | Completion time |

Allowed followup_status values:

- pending
- completed
- cancelled
- failed

### Sample Rows

| followup_id | lead_id | followup_type | scheduled_at | followup_status |
|---|---|---|---|---|
| FUP001 | LED001 | demo_reminder | 2026-12-17 10:00:00 | pending |
| FUP002 | LED002 | initial_followup | 2026-12-16 12:00:00 | pending |
| FUP003 | LED003 | post_demo_followup | 2026-12-19 10:00:00 | completed |

---

## 9. Table: conversations

Maintains student interactions with the AI agent and admissions team.

| Field | Type | Example | Notes |
|---|---|---|---|
| conversation_id | TEXT | CONV001 | Primary Key |
| student_id | TEXT | STU001 | Foreign Key → students.student_id |
| lead_id | TEXT | LED001 | Foreign Key → leads.lead_id |
| sender_type | TEXT | student | Message sender |
| message_text | TEXT | I want to know about Python | Message content |
| channel | TEXT | website | Communication channel |
| created_at | TIMESTAMP | 2026-12-15 10:45:00 | Message timestamp |

Allowed sender_type values:

- student
- agent
- counsellor

Supported channel examples:

- website
- whatsapp
- phone
- email

### Sample Rows

| conversation_id | student_id | lead_id | sender_type | message_text | channel |
|---|---|---|---|---|---|
| CONV001 | STU001 | LED001 | student | I want to know about Python | website |
| CONV002 | STU001 | LED001 | agent | We offer a 12-week Python course | website |
| CONV003 | STU002 | LED002 | student | What is the Data Analytics fee? | whatsapp |

---

## 10. Relationships Between Tables

The tables are connected through primary keys and foreign keys.

| Parent Table | Parent Key | Child Table | Foreign Key |
|---|---|---|---|
| students | student_id | leads | student_id |
| courses | course_id | leads | course_id |
| courses | course_id | demo_sessions | course_id |
| students | student_id | demo_bookings | student_id |
| leads | lead_id | demo_bookings | lead_id |
| demo_sessions | session_id | demo_bookings | session_id |
| leads | lead_id | follow_ups | lead_id |
| students | student_id | conversations | student_id |
| leads | lead_id | conversations | lead_id |

### Relationship Overview

```text
STUDENTS
   |
   |--- LEADS
   |      |
   |      |--- FOLLOW_UPS
   |      |
   |      |--- CONVERSATIONS
   |      |
   |      |--- DEMO_BOOKINGS
   |                |
   |                |
   |           DEMO_SESSIONS
   |
   |
COURSES
   |
   |--- LEADS
   |
   |--- DEMO_SESSIONS
```

### Relationship Rules

- One student can have multiple leads over time.
- One course can be associated with multiple leads.
- One course can have multiple demo sessions.
- One lead can have multiple follow-up activities.
- One lead can have multiple conversation messages.
- One demo session can have multiple student bookings.
- Each demo booking belongs to one student and one demo session.

---

## 11. Data Validation Rules

1. Every table must have a unique primary key.
2. Student and course references must point to existing records.
3. A demo booking cannot exceed the session capacity.
4. A student should not have duplicate active bookings for the same session.
5. Course fees must be greater than or equal to zero.
6. Course duration must be greater than zero.
7. Follow-up scheduled dates must be valid.
8. Lead and booking statuses must use the defined allowed values.
9. Only synthetic student information should be used during development.
10. Important outgoing messages must follow the human approval workflow.

---

## 12. Synthetic Data Policy

All sample records are fictional.

The development dataset must not contain:

- Real student names.
- Real phone numbers.
- Real email addresses.
- Actual student admission records.
- Confidential coaching institute information.

Synthetic records will be generated using Python Faker and controlled sample values.

## 13. Future Data Usage

This schema will support the upcoming agent functionality:

- Student enquiry lookup.
- Course information retrieval.
- Lead qualification.
- Demo-class availability checking.
- Demo-class booking.
- Automated follow-up scheduling.
- Conversation history retrieval.
- Lead status tracking.

**Development status:** Initial database schema design completed. Synthetic dataset generation and integration will be handled in subsequent development stages.