
# Coaching Institute AI Agent – System Architecture

## 1. Overview

The Coaching Institute Demo Class Lead Follow-up Agent is built using Python, LangGraph, LangChain, Google Gemini and FastAPI.

The architecture follows a tool-based agent workflow with human-in-the-loop approval for sensitive operations.

The system helps coaching institutes manage student enquiries, retrieve course information, find demo sessions, manage bookings and prepare personalized follow-up messages.

## 2. High-Level Architecture

```mermaid
flowchart TD

    A["Student / Prospective Lead"]

    subgraph Frontend["Presentation Layer"]
        B["Browser-Based Web Chat"]
    end

    subgraph Backend["API Layer"]
        C["FastAPI Application"]
        D["POST /chat"]
        E["POST /approve"]
        F["GET /health"]
    end

    subgraph Agent["LangGraph Agent Workflow"]
        G["Agent Node"]
        H["Approval Node"]
        I["Tool Execution Node"]
        J["Final AI Response"]
    end

    subgraph AI["LLM Layer"]
        K["Gemini via LangChain"]
    end

    subgraph Tools["Business Tools"]
        L["Lead and Course Tools"]
        M["Fee and Payment Tools"]
        N["Demo Booking Tools"]
        O["Follow-up Communication Tools"]
        P["Project Document Search"]
    end

    subgraph Storage["Project Data and State"]
        Q["JSON Sample Datasets"]
        R["MemorySaver Checkpointer"]
        S["YAML Client Configuration"]
    end

    T["Human Reviewer"]
    U["Optional Langfuse Tracing"]

    A --> B
    B --> C
    C --> D
    C --> E
    C --> F

    D --> G
    E --> H

    G <--> K
    G --> H

    H -->|Safe Tool| I
    H -->|Approval Required| T
    T -->|Approved| H
    T -->|Rejected| J

    I --> L
    I --> M
    I --> N
    I --> O
    I --> P

    L <--> Q
    M <--> Q
    N <--> Q
    O <--> Q
    P <--> Q

    I --> G
    G --> J

    R -.-> G
    S -.-> G
    U -.-> C
```

## 3. Main Architecture Components

### 3.1 Presentation Layer

The browser-based web chat allows students to interact with the coaching institute AI assistant.

Students can:
- Ask about available courses.
- Retrieve course fee information.
- Find demo-class sessions.
- Request demo bookings.
- Receive follow-up assistance.

The interface communicates with the backend using HTTP requests.

### 3.2 API Layer – FastAPI

FastAPI provides the application endpoints.

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Display web chat |
| `/health` | GET | Health check |
| `/chat` | POST | Process student enquiries |
| `/approve` | POST | Handle human approval decisions |

The API validates incoming requests and communicates with the LangGraph workflow.

### 3.3 LLM Layer – Google Gemini

Google Gemini is integrated through LangChain.

The LLM:
- Understands student enquiries.
- Maintains conversational context.
- Determines when tools are needed.
- Generates responses using tool results.

An offline rule-based LLM is also available for basic testing when a model is not configured.

### 3.4 Agent Workflow – LangGraph

The LangGraph workflow contains three main nodes:

**Agent Node**

Receives the conversation, invokes the LLM and determines whether a tool call is required.

**Approval Node**

Checks whether the requested tool requires human approval.

**Tool Execution Node**

Executes the requested business tool and returns its result to the agent.

The workflow can execute multiple safe tool interactions before generating the final response.

### 3.5 Human-in-the-Loop Approval

The following operations require approval:

- Sending outgoing messages.
- Confirming demo-class bookings.
- Preparing payment requests.

Workflow:

1. The agent requests a tool.
2. The approval node checks the requested action.
3. If approval is required, the action is stored as pending.
4. The human reviewer approves or rejects the action.
5. Approved actions are validated and executed.
6. Rejected actions are cancelled.

The approval mechanism prevents sensitive actions from executing without a verified approval decision.

### 3.6 Business Tools

The agent uses specialized tools for different operations.

| Tool | Responsibility |
|---|---|
| `lookup_record` | Search example records |
| `lookup_lead` | Retrieve lead information |
| `search_courses` | Search available courses |
| `lookup_course_fee` | Retrieve course fees |
| `find_demo_sessions` | Find available demo sessions |
| `book_demo_session` | Book a demo session |
| `draft_followup_message` | Prepare follow-up messages |
| `send_message` | Simulated message sending |
| `prepare_payment_request` | Prepare simulated payment requests |
| `search_project_documents` | Retrieve project documentation |

### 3.7 Data Layer

The current project uses JSON sample datasets for business information.

The agent tools interact with the available project datasets to retrieve relevant information and manage supported demo operations.

YAML configuration files provide client-specific business settings.

### 3.8 Conversation Memory

LangGraph uses a MemorySaver checkpointer.

Conversation state is maintained using thread IDs.

The state includes:
- Conversation messages.
- Pending actions.
- Approval status.
- Workflow status.
- Error information.

### 3.9 Client Configuration

The application supports different coaching institute configurations.

Examples:

- BrightPath Coaching Institute – Hyderabad.
- NorthStar Learning Academy – Bengaluru.

The configuration controls business identity, city, language, timezone, contact hours, currency and additional approval requirements.

### 3.10 Observability

Optional Langfuse integration provides tracing support for agent execution.

Tracing is enabled when valid Langfuse credentials are configured.

## 4. End-to-End Workflow

1. A student submits an enquiry through the web chat.
2. FastAPI receives and validates the request.
3. The request is passed to LangGraph.
4. The agent node invokes the configured LLM.
5. The LLM decides whether a business tool is required.
6. The approval node checks the tool request.
7. Safe tools execute directly.
8. Sensitive operations wait for human approval.
9. Approved operations execute through the tool node.
10. Tool results return to the agent node.
11. The LLM generates the final response.
12. FastAPI returns the response to the browser.

## 5. Technology Summary

| Component | Technology |
|---|---|
| Programming Language | Python |
| Agent Framework | LangGraph |
| LLM Integration | LangChain |
| Language Model | Google Gemini |
| Backend | FastAPI |
| State Management | LangGraph MemorySaver |
| Business Data | JSON |
| Configuration | YAML |
| Observability | Langfuse |
| Testing | Pytest |
| Deployment | Render |
| Containerization | Docker |

## 6. Security and Safety

The architecture incorporates several safeguards:

- Human approval for sensitive actions.
- Input validation through Pydantic.
- Validation of requested business operations.
- Verification of approval against the pending action.
- No real payment processing.
- No claim of successful message delivery without confirmation.
- API keys and credentials are maintained outside source control.

## 7. Current Limitations

- JSON sample data is shared rather than isolated by production tenant.
- WhatsApp delivery is simulated.
- Payment processing is not implemented.
- Production authentication and tenant-level access controls require further development.

## 8. Conclusion

The architecture combines LLM reasoning, tool execution, conversation state management and human approval to create an AI-powered admissions assistant.

The modular design supports reusable client configurations and provides a foundation for future coaching institute automation.
```

## 3. Check the Mermaid diagram

After saving the file:

1. Open `README.md`.
2. Confirm the architecture reference is present.
3. Open `docs/architecture.md`.
4. In VS Code, install the **Markdown Preview Mermaid Support** extension if needed.
5. Press `Ctrl + Shift + V` to preview the Markdown.

<AsyncImageGroup query={["GitHub markdown Mermaid flowchart architecture diagram rendered example","VS Code Mermaid markdown preview architecture diagram example"]} aspectRatio="5:4" layout="carousel"/>

You should see a properly rendered architecture flowchart rather than raw Mermaid code.

## 4. Verify both documentation files

Run these commands in PowerShell:

```powershell
git status
```

Then:

```powershell
Test-Path README.md
Test-Path docs/architecture.md
```

Both should return:

```text
True
True
```

## 5. Day 18 progress

<box border radius="lg" padding={3} gap={3}>
  <title size="lg">Documentation progress</title>
  <row align="center" justify="between">
    **Step 1 – README.md**
    <badge color="success">Completed</badge>
  </row>
  <row align="center" justify="between">
    **Step 2 – Architecture diagram**
    <badge color="info">In progress</badge>
  </row>
  <row align="center" justify="between">
    **Step 3 – Verify documentation**
    <badge color="secondary">Pending</badge>
  </row>
  <row align="center" justify="between">
    **Step 4 – Demo video**
    <badge color="secondary">Pending</badge>
  </row>
  <row align="center" justify="between">
    **Step 5 – GitHub PR**
    <badge color="secondary">Pending</badge>
  </row>
</box>

**One important detail:** This diagram reflects your actual three-node LangGraph implementation (`agent`, `approval`, `tools`), including the tool-result loop and approval checks.

When you finish creating `docs/architecture.md`, share a screenshot or simply say **Done**. Then we'll move to Step 3: validating the README and architecture against your running application before committing anything.