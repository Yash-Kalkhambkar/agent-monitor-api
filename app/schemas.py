# schemas.py — Pydantic models used for request validation and response serialization.
# Keeps API contracts separate from the database layer.

from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel


# ── Auth schemas ──────────────────────────────────────────────────────────────

# Body sent when registering a new user
class UserCreate(BaseModel):
    username: str
    password: str


# Shape of the user object returned after registration
class UserOut(BaseModel):
    id: UUID
    username: str

    model_config = {"from_attributes": True}


# Shape of the JWT response returned after a successful login
class Token(BaseModel):
    access_token: str
    token_type: str


# ── Agent schemas ─────────────────────────────────────────────────────────────

# Body sent when creating a new agent
class AgentCreate(BaseModel):
    name: str
    type: str
    status: Optional[str] = "stopped"


# Body sent when updating an agent's status
class StatusUpdate(BaseModel):
    status: str
    note: Optional[str] = None


# Shape of a single status log entry returned in responses
class StatusLogOut(BaseModel):
    id: UUID
    agent_id: UUID
    status: str
    note: Optional[str]
    changed_at: datetime

    model_config = {"from_attributes": True}


# Basic agent response (no logs embedded)
class AgentOut(BaseModel):
    id: UUID
    name: str
    type: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# Extended agent response that includes the five most recent status logs
class AgentDetail(AgentOut):
    recent_logs: List[StatusLogOut] = []


# ── LLM summary schema ────────────────────────────────────────────────────────

# Shape of the AI-generated health summary response
class SummaryOut(BaseModel):
    agent_id: UUID
    agent_name: str
    summary: str
    generated_at: datetime


# ── Health check schema ───────────────────────────────────────────────────────

# Shape of the /health endpoint response
class HealthOut(BaseModel):
    status: str
    db: str
    llm: str
