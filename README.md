# ai_chat

AI Chat service: talk to LLMs from several providers (Groq, Gemini) through LangChain.

Work is planned in tasks, see [`docs/`](docs/).

## Development workflow

- `main`: stable. `develop`: integration branch.
- One feature branch per task, created from `develop`:
  `feature/task-001-llm-providers-and-chat-core`.
- No direct commits to `develop` or `main`; merge through a pull request.
- Commit messages follow Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`).
