
# Client Adoption Kit

## Overview

The Coaching Institute AI Assistant is designed to be
adapted for different coaching institutes through
client-specific YAML configuration.

The same Python agent code can be reused by changing
the active client configuration.

## 1. Client Onboarding

To onboard a new coaching institute:

1. Copy the existing client configuration.
2. Update the institute name.
3. Update the business type and city.
4. Configure the preferred language.
5. Set the business timezone.
6. Configure business contact hours.
7. Set the currency.
8. Review the human approval requirements.

Save the configuration under:

`config/client.yaml`

## 2. Data Preparation

Prepare the institute's student, lead, course and demo
session data using the formats documented in DATA_SCHEMA.md.

The current implementation uses shared JSON sample data.
Before onboarding independent real businesses, configure
separate tenant-specific data storage and access controls.

Do not upload real student information into the demo
environment without appropriate authorization and safeguards.

## 3. Environment Configuration

Configure the model and credentials in `.env`.

Example:

```env
LLM_MODEL=google_genai:gemini-3.5-flash-lite
GOOGLE_API_KEY=your_api_key

CLIENT_CONFIG_PATH=config/client.yaml
```

Langfuse tracing can be enabled using its public key,
secret key and host settings.

Never commit API keys or secrets to GitHub.

## 4. Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
uvicorn app.api:app --reload
```

Open:

http://localhost:8000

Health check:

http://localhost:8000/health

## 5. Docker Deployment

Build and start:

```bash
docker compose up --build
```

The web application is available at:

http://localhost:8000

Configure the environment variables securely in the
deployment platform.

## 6. Human Approval

The following actions require human approval:

- Sending messages.
- Confirming demo bookings.
- Preparing payment requests.

The client configuration can add approval requirements.
It cannot remove mandatory safety checks.

## 7. Second Client Swap Test

The same agent was tested using two client configurations.

### Client A

- Name: BrightPath Coaching Institute
- City: Hyderabad
- Contact hours: 09:00-21:00

### Client B

- Name: NorthStar Learning Academy
- City: Bengaluru
- Contact hours: 08:30-20:00

To switch clients, change:

```env
CLIENT_CONFIG_PATH=config/client.second.yaml
```

Restart the application.

No changes to the agent's Python implementation are
required for this configuration swap.

Automated tests:

```bash
pytest -q tests/test_client_config.py
```

## 8. Current Limitations

- The current sample data is shared JSON data.
- Client-specific database isolation is not yet implemented.
- WhatsApp integration is still a demo implementation.
- Real message delivery requires a configured communication provider.
- Production onboarding requires tenant-level data access controls.

## 9. Adoption Outcome

The project now supports a reusable client configuration
approach for coaching institutes.

The agent's business identity, location, language,
timezone, contact hours, currency and additional approval
requirements can be configured without modifying the
agent's core Python workflow.
