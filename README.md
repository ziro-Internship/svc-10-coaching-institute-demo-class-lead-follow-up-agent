# SVC-10 | Coaching Institute Demo Class Lead Follow-up Agent

An AI-powered admissions assistant that helps coaching institutes manage student enquiries, retrieve course information, check demo-class availability, manage bookings and prepare personalized follow-up messages.

Built using Python, LangGraph, LangChain, Gemini and FastAPI as part of the Ziro.digital AI Agent Internship.

**Live Demo:** https://coaching-institute-demo-class-lead.onrender.com

**GitHub Repository:** https://github.com/ziro-Internship/svc-10-coaching-institute-demo-class-lead-follow-up-agent

---

## 1. Problem Statement

Coaching institutes receive student enquiries through websites, advertisements, referrals and social media.

However, delayed responses, missed follow-ups and manual demo-class scheduling can result in losing potential students.

Admissions counsellors also spend significant time answering repetitive questions about courses, fees and demo sessions.

This project addresses these challenges through an AI-powered agent that assists with student engagement and admissions workflows while keeping humans involved in important decisions.

## 2. Project Objectives

- Respond to student enquiries efficiently.
- Retrieve accurate course information.
- Provide course fee information.
- Search available demo-class sessions.
- Support demo-class booking.
- Generate personalized follow-up messages.
- Retrieve and manage student lead information.
- Require human approval before important actions.
- Support reusable configurations for different coaching institutes.

## 3. Key Features

### AI-powered Student Assistance
- Understands student enquiries using an LLM.
- Maintains conversation context.
- Provides course-related information.
- Answers questions using available project data.

### Course and Lead Management
- Search coaching courses.
- Retrieve course fees.
- Look up student lead records.
- Retrieve relevant project documentation.

### Demo-Class Management
- Find available demo-class sessions.
- Check session capacity.
- Validate booking information.
- Prevent duplicate bookings.
- Support demo booking with human approval.

### Follow-up Communication
- Generate personalized follow-up messages.
- Prepare messages for student communication.
- Require human approval before sending messages.

### Human-in-the-Loop Approval
The following actions require human approval:

- Sending outgoing messages.
- Confirming demo-class bookings.
- Preparing payment requests.

The agent checks the requested action and waits for an approval or rejection decision before proceeding.

### Multi-Client Configuration
The same agent implementation supports different coaching institute configurations through YAML files.

Example clients:

- BrightPath Coaching Institute – Hyderabad.
- NorthStar Learning Academy – Bengaluru.

Client configurations include business name, city, language, timezone, contact hours, currency and approval requirements.

### Additional Capabilities
- FastAPI backend.
- Browser-based chat interface.
- Langfuse tracing integration.
- Automated tests using Pytest.
- Conversation evaluation framework.
- Docker containerization.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| LangGraph | Agent workflow orchestration |
| LangChain | LLM and tool integration |
| Google Gemini | AI-powered reasoning |
| FastAPI | Backend API |
| Pydantic | Request validation |
| JSON | Sample business data storage |
| YAML | Client configuration |
| Langfuse | Agent observability and tracing |
| Pytest | Automated testing |
| Docker | Application containerization |
| Render | Cloud deployment |
| GitHub | Version control and collaboration |

## 5. System Architecture

The application follows a tool-based agent architecture.

1. A student sends an enquiry through the browser-based chat interface.
2. FastAPI receives the request.
3. LangGraph manages the agent workflow.
4. Gemini processes the enquiry and decides whether a tool is required.
5. The approval node checks whether the requested action requires human approval.
6. Safe tools execute directly.
7. Approval-required actions wait for a human decision.
8. Approved actions execute through the appropriate tool.
9. Tool results return to the agent.
10. The agent generates the final response.

### Architecture Diagram

See [docs/architecture.md](docs/architecture.md) for the complete architecture diagram.

## 6. Project Structure

```text
svc-10-coaching-institute-demo-class-lead-follow-up-agent/
│
├── app/
│   ├── api.py
│   ├── graph.py
│   ├── llm.py
│   ├── state.py
│   ├── client_config.py
│   ├── tracing.py
│   │
│   ├── prompts/
│   │   └── system.md
│   │
│   └── tools/
│       ├── __init__.py
│       ├── coaching_tools.py
│       ├── calendar_tools.py
│       ├── communication_tools.py
│       ├── payment_tools.py
│       ├── document_tools.py
│       └── example_tool.py
│
├── config/
│   ├── client.yaml
│   └── client.second.yaml
│
├── data/
│   ├── courses.json
│   ├── leads.json
│   ├── demo_sessions.json
│   └── other sample datasets
│
├── docs/
│   └── architecture.md
│
├── evals/
│   ├── conversations.yaml
│   └── run_evals.py
│
├── tests/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── README.md
├── DESIGN.md
├── ADOPTION.md
├── DATA_SCHEMA.md
├── DATA_CARD.md
└── EVALS.md
```

## 7. Installation and Setup

### Prerequisites

- Python 3.12 or compatible Python version.
- Git.
- Google Gemini API key for real LLM functionality.
- Docker (optional).

### Step 1: Clone the repository

```bash
git clone https://github.com/ziro-Internship/svc-10-coaching-institute-demo-class-lead-follow-up-agent.git
```

### Step 2: Navigate to the project

```bash
cd svc-10-coaching-institute-demo-class-lead-follow-up-agent
```

### Step 3: Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure environment variables

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Configure the following variables in `.env`:

```env
LLM_MODEL=google_genai:gemini-2.5-flash
GOOGLE_API_KEY=your_google_api_key

CLIENT_CONFIG_PATH=config/client.yaml

LANGFUSE_PUBLIC_KEY=
LANGFUSE_SECRET_KEY=
LANGFUSE_HOST=https://cloud.langfuse.com
```

Use a Gemini model currently available to your API account. The model name above is an example and can be changed as needed.

**Important:** Never commit your `.env` file or API keys to GitHub.

## 8. Running the Application

### Run the agent in terminal mode

```bash
python -m app.graph
```

### Start the FastAPI application

```bash
uvicorn app.api:app --reload
```

Open the browser:

- Web Chat: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

## 9. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Browser-based chat interface |
| GET | `/health` | Application health check |
| POST | `/chat` | Submit a student enquiry |
| POST | `/approve` | Approve or reject a pending action |

### Chat Request Example

`POST /chat`

```json
{
  "thread_id": "student-session-001",
  "message": "Show me available Python courses"
}
```

### Approval Request Example

`POST /approve`

```json
{
  "thread_id": "student-session-001",
  "approve": true
}
```

Use `approve: false` to reject the pending action.

The approval endpoint verifies that a pending action exists for the conversation before processing the decision.

## 10. Human Approval Workflow

The project uses a human-in-the-loop approach for sensitive operations.

```text
Student Request
      |
      v
Agent Reasoning
      |
      v
Tool Request
      |
      v
Approval Check
      |
      v
Human Decision
   /       \
Approve    Reject
   |         |
   v         v
Execute    Cancel
   |
   v
Final Response
```

This approach helps prevent unauthorized outgoing actions and keeps admissions counsellors involved in important decisions.

## 11. Multi-Client Configuration

The agent supports different client settings through YAML configuration.

### Default Client

`config/client.yaml`

- Business: BrightPath Coaching Institute
- City: Hyderabad
- Language: English
- Timezone: Asia/Kolkata
- Contact hours: 09:00–21:00
- Currency: INR

### Second Client

`config/client.second.yaml`

- Business: NorthStar Learning Academy
- City: Bengaluru
- Language: English
- Timezone: Asia/Kolkata
- Contact hours: 08:30–20:00
- Currency: INR

To switch configurations, update:

```env
CLIENT_CONFIG_PATH=config/client.second.yaml
```

Restart the application to load the selected configuration.

The existing Python agent workflow can be reused without changing its core implementation.

## 12. Observability

The project supports optional Langfuse integration.

When valid Langfuse credentials are configured, the application attaches a Langfuse callback handler to agent execution.

This supports monitoring and tracing of LLM and agent activity.

Tracing can be disabled by leaving the Langfuse credentials empty.

## 13. Docker Setup

Build and start the application:

```bash
docker compose up --build
```

Open:

```text
http://localhost:8000
```

Stop the application:

```bash
docker compose down
```

The Docker Compose configuration includes a persistent volume for application data and a health check.

## 14. Testing and Evaluation

Run the complete automated test suite:

```bash
pytest -v
```

Run the conversation evaluation suite:

```bash
python evals/run_evals.py
```

The tests and evaluations help validate:

- Agent workflow execution.
- Tool calling.
- Course and lead lookup.
- Demo session search.
- Demo booking validation.
- Duplicate booking prevention.
- Human approval and rejection.
- Client configuration.
- Conversation handling.

## 15. Current Limitations

- The project currently uses shared JSON sample datasets.
- Independent production database isolation for multiple clients is not implemented.
- Message sending is a simulated demonstration implementation, not a live WhatsApp delivery integration.
- Payment requests are simulated; the project does not process actual payments.
- Production deployment requires appropriate authentication, access controls, tenant isolation and persistent storage.
- Real communication-provider integration requires additional configuration.

## 16. Future Improvements

- Integrate a real WhatsApp Business API provider.
- Implement production database storage.
- Introduce tenant-specific data isolation.
- Add automated follow-up scheduling and reminders.
- Develop an admissions counsellor dashboard.
- Add lead conversion analytics.
- Improve monitoring and production observability.
- Introduce authentication and role-based access control.

## 17. Deployment

The application is deployed on Render.

**Live Application:**

https://coaching-institute-demo-class-lead.onrender.com

**GitHub Repository:**

https://github.com/ziro-Internship/svc-10-coaching-institute-demo-class-lead-follow-up-agent

## 18. Project Outcome

The Coaching Institute Demo Class Lead Follow-up Agent demonstrates how agentic AI can support admissions teams by combining:

- LLM-powered reasoning.
- Tool-based information retrieval.
- Demo-class management.
- Follow-up message preparation.
- Human approval and safety controls.
- Reusable client configurations.
- API-based application access.

The goal is to reduce repetitive admissions work, improve student engagement and help coaching institutes manage enquiries more efficiently while keeping important decisions under human supervision.

---

**Developed as part of the Ziro.digital AI Agent Internship.**

#ZiroAgentInternship #AgenticAI #LangGraph #Python #GenerativeAI