# SVC-10 | Coaching Institute Demo Class Lead Follow-up Agent

An AI-powered lead management and follow-up assistant designed to help coaching institutes respond to student enquiries, manage demo-class bookings, and improve student enrolment.

Built as part of the Ziro.digital 20-Day AI Agent Internship.

## Problem Statement

Coaching institutes receive student enquiries through advertisements, websites, and other communication channels. However, delayed responses, missed follow-ups, and manual lead management can result in losing potential students.

This project aims to automate the initial student engagement and follow-up process while keeping admissions counsellors involved in important decisions.

## Target Users

- Coaching institute admissions counsellors.
- Admission and sales teams.
- Coaching institute administrators.

## Project Objectives

1. Respond to student enquiries quickly.
2. Provide accurate course information.
3. Help students find suitable demo-class slots.
4. Support demo-class booking.
5. Automate follow-up communication.
6. Track student enquiry and enrolment status.
7. Keep human approval for important outgoing actions.

## Proposed Agent Workflow

1. Receive a student enquiry.
2. Understand the student's requirements.
3. Retrieve relevant course information.
4. Check demo-class availability.
5. Prepare a demo booking or follow-up action.
6. Request human approval before sending important messages.
7. Execute the approved action.
8. Maintain student interaction history.

## Current Implementation

The repository currently provides a starter LangGraph agent framework with:

- LangGraph-based agent orchestration.
- Agent state management.
- Offline rule-based LLM for testing.
- Tool calling functionality.
- Human approval workflow for risky actions.
- JSON-based sample records.
- FastAPI endpoints.
- Pytest-based automated tests.
- Basic conversation evaluations.

The current tools are demonstration implementations and will be customized for coaching institute operations during development.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| LangGraph | Agent workflow orchestration |
| LangChain | LLM and tool integration |
| Gemini / Groq | Planned LLM integration |
| FastAPI | Backend API |
| JSON | Initial sample data storage |
| Pytest | Automated testing |
| Docker | Containerization |

## Project Structure

```text
app/
    api.py
    graph.py
    llm.py
    state.py
    prompts/
    tools/

config/
data/
evals/
scripts/
tests/

.env.example
requirements.txt
README.md
PROBLEM.md
DESIGN.md
DATA_SCHEMA.md
DATA_CARD.md
EVALS.md
ADOPTION.md
Dockerfile
docker-compose.yml
```

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/ziro-Internship/svc-10-coaching-institute-demo-class-lead-follow-up-agent.git
```

### 2. Enter the project directory

```bash
cd svc-10-coaching-institute-demo-class-lead-follow-up-agent
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

```bash
Copy-Item .env.example .env
```

### 7. Generate sample data

```bash
python scripts/generate_data.py --rows 200
```

### 8. Run the agent

```bash
python -m app.graph
```

### 9. Run the API

```bash
uvicorn app.api:app --reload
```

API documentation:

http://localhost:8000/docs

## Testing

Run automated tests:

```bash
pytest -q
```

Run conversation evaluations:

```bash
python evals/run_evals.py
```

## Development Roadmap

The planned improvements include:

- Coaching institute-specific course information retrieval.
- Student lead management.
- Demo-class availability checking.
- Demo-class booking.
- Automated follow-up scheduling.
- Student conversation history.
- WhatsApp integration.
- Lead qualification and tracking.
- Admissions counsellor approval workflow.
- Lead conversion analytics.

## Human-in-the-Loop

Important outgoing communication should require human approval before execution.

The agent should not invent course details, fees, availability, or student information.

## Development Status

Initial project setup and starter agent architecture review.

The coaching institute-specific features will be implemented progressively during the internship.