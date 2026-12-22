# DESIGN.md – Coaching Institute Demo Class Lead Follow-up Agent

## 1. Project Overview

The Coaching Institute Demo Class Lead Follow-up Agent is an AI-powered assistant designed to automate student enquiry handling, course information retrieval, demo class scheduling, and lead follow-ups.

The agent uses Python, LangChain, and LangGraph to manage a structured workflow with conditional routing and human approval.

The main objective is to help coaching institutes respond to student enquiries quickly, reduce missed demo bookings, and improve admission follow-up efficiency.

## 2. Agent Architecture

The system follows a graph-based architecture using LangGraph.

The graph consists of:
- State management
- LLM-powered reasoning
- Tool execution
- Conditional routing
- Human-in-the-loop approval
- Lead status updates

## 3. Agent State

The agent maintains a shared state throughout the workflow.

| Field | Description |
|---|---|
| lead_id | Unique student lead identifier |
| student_name | Student's name |
| phone | Student contact number |
| course_interest | Course selected by the student |
| enquiry | Original student enquiry |
| qualification_status | Lead qualification result |
| course_details | Retrieved course information |
| preferred_demo_date | Student's preferred date |
| available_slots | Available demo slots |
| selected_slot | Selected demo slot |
| booking_status | Current booking status |
| approval_status | Human approval status |
| follow_up_message | Generated follow-up message |
| follow_up_status | Follow-up progress |
| lead_status | Current lead stage |
| next_action | Next action in the workflow |
| error | Error information, if any |

## 4. Agent Tools

### Tool 1: Course Information Search
Retrieves course names, descriptions, duration, fees and eligibility information from the institute's course records.

### Tool 2: Lead Management
Creates, retrieves and updates student lead records.

### Tool 3: Demo Slot Availability
Checks available demo class sessions and prevents scheduling conflicts.

### Tool 4: Demo Booking
Creates a demo booking after the required human approval.

### Tool 5: Follow-up Message Generator
Generates personalized follow-up messages based on the student's enquiry and demo attendance status.

### Tool 6: Follow-up Tracker
Tracks pending follow-ups, responses and lead progress.

### Tool 7: Notification Sender
Sends approved WhatsApp or other supported communication templates.

External notifications must not be sent without the required human approval.

## 5. LangGraph Nodes

| Node | Responsibility |
|---|---|
| START | Receives a new enquiry |
| intake_lead | Validates and collects student details |
| retrieve_course | Retrieves relevant course information |
| qualify_lead | Understands student intent and requirements |
| route_request | Determines the next workflow |
| check_demo_slots | Checks available demo sessions |
| prepare_booking | Prepares booking details |
| booking_approval | Requests human approval |
| book_demo | Creates the approved demo booking |
| generate_followup | Generates a personalized follow-up |
| message_approval | Requests approval before sending |
| send_followup | Sends the approved communication |
| update_lead | Updates lead status |
| human_handoff | Transfers complex queries to a counsellor |
| END | Completes the current workflow |

## 6. Conditional Routing

The agent uses conditional edges to decide what happens next.

1. If the student asks about a course, retrieve course information.
2. If the student is interested in a demo, check available slots.
3. If the student has a fee negotiation or scholarship request, route to a human counsellor.
4. If required student details are missing, request clarification.
5. If a demo slot is available, prepare the booking.
6. If no demo slot is available, offer alternative slots.
7. If the booking is approved, confirm the booking.
8. If approval is rejected, return the request for correction or human handling.
9. If a follow-up is required, generate a personalized message.
10. Send the message only after the required human approval.

## 7. Human-in-the-Loop Approval

Human approval is important for maintaining control over business operations.

### Approval Point 1: Demo Booking

Before creating a confirmed demo booking, the agent presents the student details, selected course and requested slot to an admissions counsellor.

The counsellor can:
- Approve the booking.
- Reject the booking.
- Request changes.

### Approval Point 2: Outgoing Communication

Before sending important WhatsApp follow-up messages, the agent presents the generated message to a human for review.

The counsellor can approve, edit or reject the message.

### Human Counsellor Responsibilities

The counsellor handles:
- Fee negotiations.
- Scholarship decisions.
- Complex student enquiries.
- Special admission requests.

## 8. Workflow Diagram

```mermaid
flowchart TD
    A([START: Student Enquiry]) --> B[Intake and Validate Lead]
    B --> C[Retrieve Course Information]
    C --> D[Qualify Student Lead]
    D --> E{Conditional Routing}

    E -->|Course Enquiry| C
    E -->|Demo Request| F[Check Available Demo Slots]
    E -->|Fee or Scholarship Query| H[Human Counsellor]
    E -->|Missing Details| I[Request Clarification]

    F --> J{Slot Available?}
    J -->|No| K[Suggest Alternative Slots]
    K --> F
    J -->|Yes| L[Prepare Booking]

    L --> M{Human Booking Approval}
    M -->|Rejected| H
    M -->|Approved| N[Confirm Demo Booking]

    N --> O[Generate Follow-up Message]
    O --> P{Human Message Approval}

    P -->|Rejected or Edit| O
    P -->|Approved| Q[Send Follow-up]
    Q --> R[Update Lead Status]
    R --> S([END])

    H --> T[Counsellor Handles Request]
    T --> R
    I --> B
```

## 9. Error Handling

The agent should handle the following situations:

- Missing student details.
- Invalid contact information.
- Course information not found.
- No available demo slots.
- Duplicate booking requests.
- Human approval rejection.
- Notification delivery failure.
- LLM or tool execution failure.

Errors should be recorded in the agent state and routed to an appropriate retry or human-handling path.

## 10. Data Sources

The agent uses the project's synthetic datasets:

- leads.json
- students.json
- courses.json
- demo_sessions.json
- demo_bookings.json
- follow_ups.json
- conversations.json

These datasets provide sample information for designing and testing the agent workflow without exposing actual student records.

## 11. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main development language |
| LangChain | LLM and tool integration |
| LangGraph | Agent workflow and state management |
| LLM | Natural language understanding and response generation |
| JSON | Synthetic data storage |
| FastAPI | Planned API layer |

## 12. Expected Outcome

The planned agent will provide a structured workflow for managing student enquiries, retrieving course information, qualifying leads, booking demo classes with human approval, and managing follow-ups.

The design prioritizes reliability, transparent routing, human control and responsible handling of student information.