# routers/agents.py — CRUD endpoints for agents plus the LLM summary endpoint.
# Every endpoint requires a valid Bearer JWT token.

from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_user
from app.database import get_db
from app.models import Agent, StatusLog, User
from app.schemas import AgentCreate, AgentDetail, AgentOut, StatusUpdate, SummaryOut
from app.services.llm import get_agent_summary

router = APIRouter(prefix="/agents", tags=["agents"])


# Create a new agent record. Returns 409 if the agent name already exists.
@router.post("/", response_model=AgentOut, status_code=status.HTTP_201_CREATED)
async def create_agent(
    body: AgentCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    # Reject duplicate agent names
    result = await db.execute(select(Agent).where(Agent.name == body.name))
    if result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Agent name already exists",
        )

    agent = Agent(name=body.name, type=body.type, status=body.status)
    db.add(agent)

    # Flush so PostgreSQL assigns agent.id before we reference it in the log row
    await db.flush()

    # Record the initial status in the log
    log = StatusLog(agent_id=agent.id, status=body.status, note="Agent created")
    db.add(log)

    await db.commit()
    await db.refresh(agent)
    return agent


# Update an agent's status and append a new entry to its status log.
@router.patch("/{agent_id}/status", response_model=AgentOut)
async def update_status(
    agent_id: UUID,
    body: StatusUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    # Fetch the agent or return 404
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalars().first()
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    # Apply the status change and update the timestamp manually (async ORM quirk)
    agent.status = body.status
    agent.updated_at = datetime.utcnow()

    # Append a log entry for this status transition
    log = StatusLog(agent_id=agent.id, status=body.status, note=body.note)
    db.add(log)

    await db.commit()
    await db.refresh(agent)
    return agent


# Return a flat list of all agents (no logs embedded).
@router.get("/", response_model=list[AgentOut])
async def list_agents(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Agent).order_by(Agent.created_at.desc()))
    return result.scalars().all()


# Return a single agent with its five most recent status log entries.
@router.get("/{agent_id}", response_model=AgentDetail)
async def get_agent(
    agent_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    # Fetch the agent
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalars().first()
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    # Fetch the five most recent log entries for this agent
    logs_result = await db.execute(
        select(StatusLog)
        .where(StatusLog.agent_id == agent_id)
        .order_by(StatusLog.changed_at.desc())
        .limit(5)
    )
    recent_logs = logs_result.scalars().all()

    # Build the response manually so we can attach the logs list
    return AgentDetail(
        id=agent.id,
        name=agent.name,
        type=agent.type,
        status=agent.status,
        created_at=agent.created_at,
        updated_at=agent.updated_at,
        recent_logs=recent_logs,
    )


# Call the Groq LLM to generate a one-sentence health summary for the agent.
@router.get("/{agent_id}/summary", response_model=SummaryOut)
async def agent_summary(
    agent_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    # Fetch the agent
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    agent = result.scalars().first()
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")

    # Fetch the five most recent log entries to give the LLM context
    logs_result = await db.execute(
        select(StatusLog)
        .where(StatusLog.agent_id == agent_id)
        .order_by(StatusLog.changed_at.desc())
        .limit(5)
    )
    logs = logs_result.scalars().all()

    # Format the logs into a readable string for the prompt
    if logs:
        logs_text = "; ".join(
            f"{log.status} at {log.changed_at.strftime('%Y-%m-%d %H:%M:%S')}"
            + (f" ({log.note})" if log.note else "")
            for log in logs
        )
    else:
        logs_text = "No status history available"

    # Ask the LLM for a health summary
    summary = await get_agent_summary(agent.name, agent.type, agent.status, logs_text)

    return SummaryOut(
        agent_id=agent.id,
        agent_name=agent.name,
        summary=summary,
        generated_at=datetime.utcnow(),
    )
