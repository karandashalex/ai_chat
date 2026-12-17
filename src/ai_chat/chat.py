"""Chat service: talks to a provider and keeps conversations in a store."""

from collections.abc import AsyncGenerator
from uuid import UUID, uuid4

from ai_chat.models import Conversation, Message
from ai_chat.providers.base import LLMProvider
from ai_chat.storage.conversation_store import ConversationStore


class Chat:
    """Stateless service over a conversation store.

    The provider is chosen per message, so one conversation can move between
    providers. History is stored as our own `Message` objects, so it stays
    valid when the provider changes.

    Note: two concurrent calls on the same conversation can overwrite each
    other's context; serializing them is left to the caller (see Task 003).
    """

    def __init__(self, store: ConversationStore) -> None:
        self._store = store

    def create_conversation(self, system_prompt: str | None = None) -> UUID:
        """Start a new conversation and return its id."""
        conversation_id = uuid4()
        self._store.create(conversation_id, system_prompt)
        return conversation_id

    def history(self, conversation_id: UUID) -> list[Message]:
        """Return a copy of the stored messages (without the system prompt)."""
        return list(self._store.get(conversation_id).messages)

    async def send(
        self, conversation_id: UUID, text: str, provider: LLMProvider
    ) -> str:
        """Send a user message and return the assistant reply.

        If the provider fails, nothing is saved.
        """
        user_message = Message("user", text)
        messages = self._build_messages(self._store.get(conversation_id), user_message)
        reply = await provider.generate(messages)
        self._store.append(conversation_id, [user_message, Message("assistant", reply)])
        return reply

    async def stream(
        self, conversation_id: UUID, text: str, provider: LLMProvider
    ) -> AsyncGenerator[str, None]:
        """Send a user message and yield the reply chunk by chunk.

        The exchange is saved only after the stream is fully consumed: a failed
        or abandoned stream leaves the history unchanged.
        """
        user_message = Message("user", text)
        messages = self._build_messages(self._store.get(conversation_id), user_message)

        parts: list[str] = []
        async for chunk in provider.stream(messages):
            parts.append(chunk)
            yield chunk

        reply = Message("assistant", "".join(parts))
        self._store.append(conversation_id, [user_message, reply])

    @staticmethod
    def _build_messages(
        conversation: Conversation, user_message: Message
    ) -> list[Message]:
        """Provider input: system prompt (if any), history, the new message."""

        system = (
            [Message("system", conversation.system_prompt)]
            if conversation.system_prompt
            else []
        )
        return [*system, *conversation.messages, user_message]
