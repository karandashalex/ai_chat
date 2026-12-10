# ai_chat

AI Chat service: talk to LLMs from several providers (Groq, Gemini) through LangChain.

Work is planned in tasks, see [`docs/`](docs/).

## Setup

Requires Python 3.12+ (developed on 3.14) and [Poetry](https://python-poetry.org/).

```
poetry env use 3.14
poetry install
cp .env.example .env   # then fill in your keys
```

API keys (a provider is available only if its key is set):

- Groq: https://console.groq.com/keys -> `GROQ_API_KEY`
- Gemini: https://aistudio.google.com/apikey -> `GOOGLE_API_KEY`

Default models are set in `src/ai_chat/config.py`; override them with `GROQ_MODEL`
and `GEMINI_MODEL` in `.env`. Free tiers have rate limits (Gemini's free daily
quota is small), so a provider may answer with a quota error: the chat shows it
and keeps working.

Settings are read from environment variables. The scripts load `.env` themselves
(it is found from the script location, so the working directory does not matter).

## Try it in the console

```
poetry run python scripts/chat_cli.py [provider]    # default: groq
poetry run python scripts/compare_providers.py "Explain recursion in one sentence"
```

Inside the chat: `/switch gemini` changes the provider and keeps the history,
`/quit` exits.

## Adding a provider

1. Create a class in `src/ai_chat/providers/` (see `groq.py`): it takes `Settings`,
   has `is_configured(settings)` and creates the LangChain model.
2. Add the key and model fields to `Settings` and the class to `PROVIDERS`
   in `providers/registry.py`.

## Checks

```
poetry run ruff format . && poetry run ruff check .
poetry run mypy
poetry run pytest
```

## Project layout

```
src/ai_chat/
  config.py      Settings: API keys and models from environment variables
  models.py      Role, Message
  errors.py      exceptions
  chat.py        Chat: history + current provider
  providers/     LLMProvider interface, LangChain base class, Groq, Gemini, registry
scripts/         manual scripts that call real providers
tests/           offline tests with a fake provider
```

## Development workflow

- `main`: stable. `develop`: integration branch.
- One feature branch per task, created from `develop`:
  `feature/task-001-llm-providers-and-chat-core`.
- No direct commits to `develop` or `main`; merge through a pull request.
- Commit messages follow Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`).
