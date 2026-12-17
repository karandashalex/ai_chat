"""Provider interface used by the chat."""

from collections.abc import AsyncIterator, Sequence
from typing import Protocol

from ai_chat.models import Message


class LLMProvider(Protocol):
    """Anything that can answer a conversation."""

    name: str

    async def generate(self, messages: Sequence[Message]) -> str:
        """Return the assistant reply for the given conversation."""
        ...

    def stream(self, messages: Sequence[Message]) -> AsyncIterator[str]:
        """Yield the assistant reply chunk by chunk."""
        ...
