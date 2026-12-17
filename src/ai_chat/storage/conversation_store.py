"""Conversation store interface used by the chat."""

from collections.abc import Sequence
from typing import Protocol
from uuid import UUID

from ai_chat.models import Conversation, Message


class ConversationStore(Protocol):
    """Anything that can store conversations."""

    def create(self, conversation_id: UUID, system_prompt: str | None = None) -> None:
        """Create an empty conversation with the given id."""
        ...

    def get(self, conversation_id: UUID) -> Conversation:
        """Return a conversation."""
        ...

    def append(self, conversation_id: UUID, messages: Sequence[Message]) -> None:
        """Add messages to the end of a conversation, in one step."""
        ...

    def delete(self, conversation_id: UUID) -> None:
        """Remove a conversation."""
        ...
