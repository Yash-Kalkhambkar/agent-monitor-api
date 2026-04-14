# Requirements Document

## Introduction

The Mini Agent Monitor API is a production-quality REST API that allows users to register, authenticate, create and manage AI agents, track their status history, and retrieve AI-generated health summaries. It is designed for hackathon demonstration and verbal walkthrough, with clean, well-commented code throughout.

## Glossary

- **API**: The Mini Agent Monitor REST API built with FastAPI.
- **Agent**: A monitored entity (e.g. a worker process, bot, or service) tracked by the system.
- **StatusLog**: An immutable record of a single status change for an Agent, including an optional note.
- **User**: A registered account that can authenticate and interact with the API.
- **JWT**: JSON Web Token — a signed, time-limited credential issued after login.
- **LLM**: Large Language Model — specifically Groq's `llama-3.1-8b-instant` used for health summaries.
- **Summary**: A single-sentence AI-generated health assessment for an Agent.

---

## Requirements

### Requirement 1: User Registration

**User Story:** As a developer, I want to register a user account, so that I can authenticate and access protected endpoints.

#### Acceptance Criteria

1. WHEN a POST request is sent to `/auth/register` with a valid `{username, password}` JSON body, THE API SHALL create a new User record and return `{id, username}` with HTTP 201.
2. WHEN a registration request is received, THE API SHALL store the password as a bcrypt hash and never store the plain-text password.
3. IF a registration request contains a username that already exists, THEN THE API SHALL return HTTP 409 with a descriptive error message.

---

### Requirement 2: User Authentication

**User Story:** As a registered user, I want to log in and receive a JWT token, so that I can access protected endpoints.

#### Acceptance Criteria

1. WHEN a POST request is sent to `/auth/token` with valid OAuth2 form fields `username` and `password`, THE API SHALL return `{access_token, token_type: "bearer"}` with HTTP 200.
2. WHEN a login request is received, THE API SHALL verify the password against the stored bcrypt hash.
3. IF the username does not exist or the password is incorrect, THEN THE API SHALL return HTTP 401 with a `WWW-Authenticate: Bearer` header.
4. THE API SHALL sign the JWT using the `SECRET_KEY` and `ALGORITHM` values from the `.env` file.
5. THE JWT SHALL include a `sub` claim containing the username and an `exp` claim set to `ACCESS_TOKEN_EXPIRE_MINUTES` minutes from the time of issue.

---

### Requirement 3: Agent Creation

**User Story:** As an authenticated user, I want to create an agent record, so that I can start monitoring it.

#### Acceptance Criteria

1. WHEN a POST request is sent to `/agents/` with a valid `{name, type, status}` JSON body and a valid Bearer token, THE API SHALL create a new Agent record and return the Agent with HTTP 201.
2. WHEN an agent is created, THE API SHALL record an initial StatusLog entry with the note "Agent created".
3. IF the agent name already exists, THEN THE API SHALL return HTTP 409 with a descriptive error message.
4. IF the request does not include a valid Bearer token, THEN THE API SHALL return HTTP 401.

---

### Requirement 4: Agent Status Update

**User Story:** As an authenticated user, I want to update an agent's status, so that I can reflect real-time operational changes.

#### Acceptance Criteria

1. WHEN a PATCH request is sent to `/agents/{agent_id}/status` with a valid `{status, note}` JSON body and a valid Bearer token, THE API SHALL update the Agent's status and return the updated Agent with HTTP 200.
2. WHEN a status update is applied, THE API SHALL append a new StatusLog entry recording the new status, the optional note, and the timestamp.
3. IF the `agent_id` does not correspond to an existing Agent, THEN THE API SHALL return HTTP 404.

---

### Requirement 5: Agent Listing

**User Story:** As an authenticated user, I want to list all agents, so that I can see the current state of my monitored fleet.

#### Acceptance Criteria

1. WHEN a GET request is sent to `/agents/` with a valid Bearer token, THE API SHALL return a list of all Agent records ordered by creation date descending with HTTP 200.
2. WHILE no agents exist, THE API SHALL return an empty list with HTTP 200.

---

### Requirement 6: Agent Detail Retrieval

**User Story:** As an authenticated user, I want to retrieve a single agent with its recent history, so that I can investigate its recent behaviour.

#### Acceptance Criteria

1. WHEN a GET request is sent to `/agents/{agent_id}` with a valid Bearer token, THE API SHALL return the Agent record along with its five most recent StatusLog entries with HTTP 200.
2. IF the `agent_id` does not correspond to an existing Agent, THEN THE API SHALL return HTTP 404.

---

### Requirement 7: LLM Health Summary

**User Story:** As an authenticated user, I want to request an AI-generated health summary for an agent, so that I can quickly understand its operational state.

#### Acceptance Criteria

1. WHEN a GET request is sent to `/agents/{agent_id}/summary` with a valid Bearer token, THE API SHALL call the Groq LLM with the agent's name, type, current status, and the five most recent log entries, and return `{agent_id, agent_name, summary, generated_at}` with HTTP 200.
2. THE LLM_Service SHALL use the system prompt "You are a concise AI operations assistant." and request a single-sentence health summary.
3. IF the Groq API call fails for any reason, THEN THE LLM_Service SHALL return the string "Summary unavailable" without raising an exception.
4. IF the `agent_id` does not correspond to an existing Agent, THEN THE API SHALL return HTTP 404.

---

### Requirement 8: Health Check Endpoint

**User Story:** As an operator, I want a public health check endpoint, so that I can verify the API and its dependencies are running.

#### Acceptance Criteria

1. WHEN a GET request is sent to `/health` without any authentication, THE API SHALL return `{status: "ok", db: "connected", llm: "configured"}` with HTTP 200.
2. WHEN the health check is performed, THE API SHALL execute a lightweight database query to confirm connectivity.
3. IF the database is unreachable, THEN THE API SHALL return `{status: "ok", db: "unavailable", llm: "configured"}` with HTTP 200.

---

### Requirement 9: Configuration and Security

**User Story:** As a developer, I want all sensitive configuration loaded from environment variables, so that secrets are never hardcoded in source code.

#### Acceptance Criteria

1. THE API SHALL load `DATABASE_URL`, `SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, and `GROQ_API_KEY` exclusively from the `.env` file via pydantic-settings.
2. THE API SHALL never include hardcoded credentials, secrets, or connection strings in any source file.
3. THE API SHALL store all passwords as bcrypt hashes using passlib.
