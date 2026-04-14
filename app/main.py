# main.py — FastAPI application entry point.
# Creates the app, registers routers, and exposes the /health endpoint.

from fastapi import FastAPI
from sqlalchemy import text

from app.config import settings
from app.database import get_db
from app.routers import agents as agents_router
from app.routers import auth as auth_router

# Initialise the FastAPI app with a title shown in the Swagger UI
app = FastAPI(
    title="Mini Agent Monitor API",
    description="Monitor AI agents, track status changes, and get LLM health summaries.",
    version="1.0.0",
)

# Register the auth router (/auth/register, /auth/token)
app.include_router(auth_router.router)

# Register the agents router (/agents/...)
app.include_router(agents_router.router)


# Health check endpoint — no authentication required.
# Verifies the database connection and confirms the LLM key is configured.
@app.get("/health", tags=["health"])
async def health_check():
    # Try a lightweight DB query to confirm connectivity
    db_status = "connected"
    try:
        async for session in get_db():
            await session.execute(text("SELECT 1"))
    except Exception:
        db_status = "unavailable"

    # Just confirm the key is present — we don't make a live LLM call here
    llm_status = "configured" if settings.GROQ_API_KEY else "not configured"

    return {"status": "ok", "db": db_status, "llm": llm_status}
