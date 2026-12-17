"""In-memory conversation store."""

from collections.abc import Sequence
from uuid import UUID

from ai_chat.errors import ConversationNotFoundError
from ai_chat.models import Conversation, Message
from ai_chat.storage.conversation_store import ConversationStore


class InMemoryStore(ConversationStore):
    """Keeps conversations in a dict; data is lost when the process exits."""

    def __init__(self) -> None:
        self._conversations: dict[UUID, Conversation] = {}

    def create(self, conversation_id: UUID, system_prompt: str | None = None) -> None:
        self._conversations[conversation_id] = Conversation(
            conversation_id, system_prompt
        )

    def get(self, conversation_id: UUID) -> Conversation:
        try:
            return self._conversations[conversation_id]
        except KeyError:
            raise ConversationNotFoundError(
                f"Conversation {conversation_id} does not exist."
            ) from None

    def append(self, conversation_id: UUID, messages: Sequence[Message]) -> None:
        self.get(conversation_id).messages.extend(messages)

    def delete(self, conversation_id: UUID) -> None:
        self.get(conversation_id)
        del self._conversations[conversation_id]
