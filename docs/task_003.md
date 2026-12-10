# Task 003: FastAPI layer

Depends on: Task 001, Task 002.

## Goal
Expose the chat as an HTTP API without changing the core (`Chat`,
providers, storage).

## Scope
- `src/ai_chat/api/`: app factory, routers, request/response schemas,
  dependencies (settings, store, provider registry, `Chat`), error handlers.
- Endpoints:
  - `GET /health`
  - `GET /providers` — configured providers only
  - `POST /conversations` — body: optional system prompt; returns id
  - `GET /conversations/{id}` — history
  - `POST /conversations/{id}/messages` — body: text, provider; returns reply
  - `POST /conversations/{id}/messages/stream` — same, Server-Sent Events
- Error mapping: unknown conversation 404, unknown/unconfigured provider 400,
  provider failure 502. One consistent error body.
- Run with `uvicorn`; store is the in-memory one, created once at startup.

## Rules
- Routes stay thin: validate, call `Chat`, map the result.
- API schemas are separate from core `Message`; no LangChain imports in `api/`.
- Same code-style rules as Task 001.

## Out of scope
Auth, rate limiting, web UI, Docker, persistent storage.

## Acceptance criteria
- API tests with `httpx` + fake provider cover every endpoint and error case.
- Manual check script in `scripts/` (or documented `curl` calls) against a
  real provider, including streaming.
- `ruff`, `mypy`, `pytest` pass; README documents how to run and call the API.
