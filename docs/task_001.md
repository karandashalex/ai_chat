# Task 001: LLM providers and chat core

## Goal
Console-usable chat that talks to an LLM and lets the user switch the
provider (Groq, Gemini) in the middle of a conversation.

## Scope
- Project setup: Poetry, Python 3.14 (fall back to 3.12 if dependencies
  do not install; keep `python = ">=3.12,<3.15"`), `src/` layout, package `ai_chat`.
- Tooling: `ruff` (lint + format), `mypy --strict`, `pytest` + `pytest-asyncio`.
- Settings loaded from `.env` via `pydantic-settings` (`GROQ_API_KEY`,
  `GOOGLE_API_KEY`, default model per provider). `.env` is git-ignored;
  provide `.env.example`.
- Everything is `async`.

## Structure
```
src/ai_chat/
  config.py               # Settings
  models.py               # Role, Message (own types, no LangChain)
  errors.py               # ChatError, ProviderError and two subclasses
  chat.py                 # Chat: send(text), switch_provider(provider)
  providers/
    base.py               # LLMProvider protocol: generate(messages) -> str
    langchain_provider.py # base class over any LangChain chat model
    groq.py               # GroqProvider(settings)
    gemini.py             # GeminiProvider(settings)
    registry.py           # "groq" | "gemini" -> provider class
scripts/
  chat_cli.py             # interactive chat, "/switch <name>", "/quit"
  compare_providers.py    # one prompt to every configured provider
tests/                    # offline, use a fake provider
```

## Rules
- LangChain is imported only inside `providers/`.
- `Chat` keeps history as a list of `Message`; history is provider-agnostic,
  so switching keeps context.
- A provider is available only if its API key is set; otherwise
  `ProviderNotConfiguredError`. Provider failures are wrapped in `ProviderError`.
- Adding a provider = one new class in `providers/` and one entry in the registry.
- Keep code simple and readable: no extra abstractions, short functions,
  type hints everywhere, English only, PEP 8 / PEP 257.
- Pick the current free-tier model for each provider from its official docs.

## Out of scope
Persistent/pluggable storage (Task 002), streaming, FastAPI (Task 003).

## Acceptance criteria
- `poetry install` works; `ruff`, `mypy`, `pytest` pass.
- Unit tests cover `Chat` (history, system prompt, switching) and the
  registry (missing key, unknown provider) with a fake provider, no network.
- `poetry run python scripts/chat_cli.py groq` holds a
  multi-turn conversation; `/switch gemini` continues it with the other model.
- README explains setup, how to get keys, and how to run the scripts.
