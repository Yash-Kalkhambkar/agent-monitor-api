# models.py — SQLAlchemy ORM models that map to PostgreSQL tables.
# Three tables: users (auth), agents (monitored agents), status_logs (history).

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


# Represents a registered API user who can authenticate and manage agents.
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)


# Represents a monitored agent (e.g. a worker process, bot, or service).
class Agent(Base):
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, nullable=False, index=True)
    type = Column(String, nullable=False)
    status = Column(String, nullable=False, default="stopped")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False,
    )

    # One agent can have many status log entries
    logs = relationship("StatusLog", back_populates="agent", lazy="select")


# Records every status change for an agent, including an optional note.
class StatusLog(Base):
    __tablename__ = "status_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(
        UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False
    )
    status = Column(String, nullable=False)
    note = Column(String, nullable=True)
    changed_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Back-reference to the parent agent
    agent = relationship("Agent", back_populates="logs")
