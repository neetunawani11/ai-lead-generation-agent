# AI Lead Generation Agent

A practical lead-intake and qualification service built with Python, FastAPI, SQLite, an optional OpenAI-compatible LLM, and n8n.

## Features

- Accept and validate customer enquiries through a REST API.
- Qualify leads with an LLM when configured, with a deterministic local fallback.
- Store leads in SQLite.
- List and retrieve stored leads.
- Optionally notify an n8n webhook after a lead is created.
- Health endpoint and automated tests.

## Architecture

`Customer form / CRM → FastAPI → lead qualification → SQLite → optional n8n webhook`

The first version deliberately keeps the AI integration optional so the project can run and be tested without paid API credentials.

## Requirements

- Python 3.11+
- Docker Desktop (optional, for n8n)
- An OpenAI-compatible API key (optional)

## Local setup

### 1. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure environment

Copy `.env.example` to `.env` and edit values as needed. The API works without an LLM key.

### 4. Run the API

```bash
uvicorn app.main:app --reload
```

Open:

- API health: http://127.0.0.1:8000/health
- Interactive API docs: http://127.0.0.1:8000/docs

## Example request

```bash
curl -X POST http://127.0.0.1:8000/leads \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Rahul Sharma",
    "email": "rahul@example.com",
    "message": "We need an AI chatbot for our website. Please send pricing this week."
  }'
```

Example response:

```json
{
  "id": 1,
  "name": "Rahul Sharma",
  "email": "rahul@example.com",
  "message": "We need an AI chatbot for our website. Please send pricing this week.",
  "priority": "high",
  "score": 85,
  "summary": "The lead is interested in an AI chatbot and requested pricing.",
  "source": "rules"
}
```

## Optional LLM configuration

Set these values in `.env`:

- `LLM_API_KEY`: provider API key
- `LLM_BASE_URL`: optional OpenAI-compatible base URL
- `LLM_MODEL`: model name supported by your provider

When a key is present, the service attempts structured lead qualification using the configured model. If the provider is unavailable or returns invalid data, it safely falls back to local rules. Do not commit real credentials.

## n8n integration

1. Start n8n locally with Docker:

   ```bash
   docker volume create n8n_data
   docker run -d --name n8n -p 5678:5678 -v n8n_data:/home/node/.n8n docker.n8n.io/n8nio/n8n
   ```

2. Open http://localhost:5678 and import `n8n/lead-notification-workflow.json`.
3. Activate the workflow and copy its production webhook URL.
4. Set `N8N_WEBHOOK_URL` in `.env` to that URL and restart the API.

The included workflow receives a lead-created event and returns a simple acknowledgement. Add an email, Slack, or CRM node in n8n and configure your own credentials to deliver notifications.

## Tests

```bash
pytest
```

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Service information |
| GET | `/health` | Health check |
| POST | `/leads` | Create and qualify a lead |
| GET | `/leads` | List leads |
| GET | `/leads/{lead_id}` | Retrieve one lead |

## Security notes

- Keep `.env` and API keys private.
- The demo API has no user authentication; do not expose it publicly as-is.
- Configure authentication, rate limiting, HTTPS, data retention, and consent before production use.
- n8n webhook URLs should be treated as secrets.

## Project status

MVP foundation: API, local qualification, SQLite persistence, optional LLM classification, optional n8n webhook integration, and tests.
