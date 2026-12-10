"""Chat session: keeps the history and talks to the current provider."""

from ai_chat.models import Message
from ai_chat.providers.base import LLMProvider


class Chat:
    """A conversation whose provider can be changed at any time.

    History is stored as our own `Message` objects, so it stays valid
    when the provider is switched.
    """

    def __init__(self, provider: LLMProvider, system_prompt: str | None = None) -> None:
        self._provider = provider
        self._history: list[Message] = []
        if system_prompt:
            self._history.append(Message("system", system_prompt))

    @property
    def provider_name(self) -> str:
        return self._provider.name

    @property
    def history(self) -> tuple[Message, ...]:
        return tuple(self._history)

    def switch_provider(self, provider: LLMProvider) -> None:
        """Use another provider for the next messages; history is kept."""
        self._provider = provider

    async def send(self, text: str) -> str:
        """Send a user message and return the assistant reply.

        If the provider fails, the history is left unchanged.
        """
        messages = [*self._history, Message("user", text)]
        reply = await self._provider.generate(messages)
        self._history = [*messages, Message("assistant", reply)]
        return reply
