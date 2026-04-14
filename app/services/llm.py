# llm.py — calls the Groq API to generate a one-sentence health summary for an agent.
# Uses the llama-3.1-8b-instant model via the official Groq Python SDK.

from groq import Groq

from app.config import settings

# Initialise the Groq client once at module load time using the API key from .env
client = Groq(api_key=settings.GROQ_API_KEY)


# Send agent details and recent log history to the LLM and return a health summary.
# Returns "Summary unavailable" if the API call fails for any reason.
async def get_agent_summary(name: str, agent_type: str, status: str, logs_text: str) -> str:
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are a concise AI operations assistant.",
                },
                {
                    "role": "user",
                    "content": (
                        f"Agent '{name}' of type '{agent_type}' has current status '{status}'. "
                        f"Recent status log: {logs_text}. "
                        "Provide a single sentence health summary."
                    ),
                },
            ],
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return "Summary unavailable"
