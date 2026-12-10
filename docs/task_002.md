# Task 002: Conversation storage and streaming

Depends on: Task 001.

## Goal
Move chat history out of `Chat` into a replaceable store, support multiple
conversations, and stream responses token by token.

## Scope
- `ConversationStore` protocol (`get`, `append`, `create`, optionally `delete`)
  and `InMemoryStore` implementation in `src/ai_chat/storage/`.
- `Chat` works with a conversation id and a store instead of its own list.
  Conversation remembers its system prompt; provider is chosen per message.
- `LLMProvider.stream(messages)` returning an async iterator of text chunks;
  `Chat.stream(text)` on top of it. Full-response `generate` stays.
- Scripts: `chat_cli.py` prints streamed output and can resume a conversation
  within the process.

## Rules
- Store implementations must be swappable without touching `Chat`
  (a future SQLite/Redis store = one new class).
- Same code-style rules as Task 001; no new abstractions beyond the store.
- Partial responses must not be saved to history if streaming fails.

## Out of scope
Persistent storage backends, FastAPI.

## Acceptance criteria
- Unit tests for `InMemoryStore` and for `Chat` with store and streaming
  (fake provider, no network), including a failed stream.
- Two conversations do not share history.
- `ruff`, `mypy`, `pytest` pass; README updated.
