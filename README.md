# Mini Agent Monitor API

A production-quality REST API for monitoring AI agents, tracking status changes, and generating LLM-powered health summaries. Built with FastAPI, PostgreSQL, and Groq.

---

## Tech Stack

- **FastAPI** — async web framework with automatic Swagger UI
- **PostgreSQL** via **SQLAlchemy (async)** + **asyncpg** driver
- **Alembic** — database migrations
- **JWT** authentication via **python-jose** + **passlib[bcrypt]**
- **Groq SDK** — LLM health summaries using `llama-3.1-8b-instant`
- **pydantic-settings** — config loaded from `.env`

---

## Project Structure

```
app/
├── main.py          # FastAPI app, router registration, /health endpoint
├── config.py        # pydantic-settings reads all values from .env
├── database.py      # Async engine, session factory, Base, get_db()
├── models.py        # SQLAlchemy: User, Agent, StatusLog
├── schemas.py       # Pydantic request/response schemas
├── auth.py          # JWT create/verify, bcrypt hashing, get_current_user
├── routers/
│   ├── auth.py      # POST /auth/register, POST /auth/token
│   └── agents.py    # Full agent CRUD + LLM summary
└── services/
    └── llm.py       # Groq API call for health summary
alembic/
└── versions/        # Auto-generated migration files
```

---

## Quick Start

### 1. Configure environment

Copy `.env` and fill in your values:

```env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/agentdb
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
GROQ_API_KEY=your-groq-api-key-here
```

### 2. Run with Docker Compose (recommended)

```bash
docker compose up --build
```

This starts PostgreSQL and the API together. Then run migrations:

```bash
docker compose exec app alembic upgrade head
```

### 3. Run locally (without Docker)

```bash
# Install dependencies
pip install -r requirements.txt

# Start PostgreSQL separately, then run migrations
alembic upgrade head

# Start the API
uvicorn app.main:app --reload
```

---

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/auth/register` | No | Register a new user |
| POST | `/auth/token` | No | Login, get JWT token |
| GET | `/health` | No | Health check |
| POST | `/agents/` | Yes | Create an agent |
| GET | `/agents/` | Yes | List all agents |
| GET | `/agents/{id}` | Yes | Get agent + recent logs |
| PATCH | `/agents/{id}/status` | Yes | Update agent status |
| GET | `/agents/{id}/summary` | Yes | LLM health summary |

### Authentication

All `/agents/` endpoints require a Bearer token in the `Authorization` header:

```
Authorization: Bearer <your_access_token>
```

---

## Example Walkthrough

```bash
# 1. Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "secret123"}'

# 2. Login (OAuth2 form fields)
curl -X POST http://localhost:8000/auth/token \
  -d "username=alice&password=secret123"

# 3. Create an agent (use token from step 2)
curl -X POST http://localhost:8000/agents/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "worker-1", "type": "data-processor", "status": "running"}'

# 4. Update status
curl -X PATCH http://localhost:8000/agents/<agent_id>/status \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"status": "error", "note": "OOM on batch 42"}'

# 5. Get LLM health summary
curl http://localhost:8000/agents/<agent_id>/summary \
  -H "Authorization: Bearer <token>"
```

---

## Interactive Docs

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
