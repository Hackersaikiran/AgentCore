# AgentCore

AgentCore is a production-ready AI agent backend built with FastAPI, MongoDB, and Hugging Face Inference. It provides a single chat endpoint that persists conversation history, tracks tokens, and maintains session-based memory.

## Highlights
- Session-based chat memory stored in MongoDB
- Rate limiting and retry/backoff for LLM calls
- Clean architecture with clear boundaries
- Structured logging and centralized exception handling

## Tech stack
- FastAPI + Uvicorn
- MongoDB (Motor)
- Pydantic v2 settings management
- Hugging Face Inference API

## Project structure
```
app/
  core/        # Cross-cutting policies (rate limiting)
  models/      # Domain models
  routers/     # HTTP boundaries
  schemas/     # API contracts
  services/    # External integrations
  utils/       # Logging and exceptions
```

## Quickstart
Prereqs: Python 3.10+, MongoDB running locally or reachable via URI.

1. Create a virtual environment:
```bash
python -m venv .venv
```

2. Install dependencies:
Windows (PowerShell)
```powershell
.\.venv\Scripts\pip install -r requirements.txt
```
macOS/Linux
```bash
.venv/bin/pip install -r requirements.txt
```

3. Create your environment file:
Windows (PowerShell)
```powershell
Copy-Item .env.example .env
```
macOS/Linux
```bash
cp .env.example .env
```
Update values in `.env` before running locally.

4. Run the API:
```bash
uvicorn app.main:app --reload
```

The service starts at http://localhost:8000 (docs at http://localhost:8000/docs).

## Configuration
AgentCore loads configuration from `.env`. The example file includes all supported keys.

| Variable | Purpose | Default |
| --- | --- | --- |
| APP_NAME | Service display name | AgentCore |
| ENVIRONMENT | development, staging, production | development |
| LOG_LEVEL | Logging verbosity | INFO |
| MONGODB_URI | MongoDB connection string | required |
| MONGODB_DB | Database name | agentcore |
| HF_API_KEY | Hugging Face API token | required |
| HF_MODEL | Hugging Face model id | mistralai/Mistral-7B-Instruct-v0.2 |
| RATE_LIMIT_MAX_REQUESTS | Requests per window | 30 |
| RATE_LIMIT_WINDOW_SECONDS | Rate limit window size | 60 |
| LLM_MAX_RETRIES | Retry attempts for LLM calls | 3 |
| LLM_RETRY_BACKOFF_SECONDS | Backoff multiplier | 1.0 |
| LLM_TIMEOUT_SECONDS | LLM timeout in seconds | 30.0 |

## API
### Health check
`GET /` returns basic status and service name.

### POST /chat
Request body:
```json
{
  "user_id": "user-123",
  "message": "Hello!",
  "session_id": "optional-session-id"
}
```

Response:
```json
{
  "session_id": "generated-or-provided",
  "response": "Hi! How can I help?",
  "tokens_used": 42,
  "created_at": "2026-02-16T12:00:00Z"
}
```

## Example request
```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user-123","message":"Tell me a joke"}'
```

## Development notes
- `.env` is ignored by git; keep secrets out of the repo.
- The service expects a reachable MongoDB instance before startup.

## License
MIT. See [LICENSE](LICENSE).
