"""Base provider that talks to any LangChain chat model."""

from collections.abc import AsyncIterator, Sequence
from textwrap import shorten

from langchain_core.language_models import BaseChatModel

from ai_chat.errors import ProviderError
from ai_chat.models import Message
from ai_chat.providers.base import LLMProvider

MAX_ERROR_LENGTH = 200


class LangChainProvider(LLMProvider):
    """Sends our messages to a LangChain chat model and returns the reply text.

    Concrete providers (Groq, Gemini) only create the model and pass it here.
    """

    def __init__(self, name: str, model: BaseChatModel) -> None:
        self.name = name
        self._model = model

    @staticmethod
    def _to_lc(messages: Sequence[Message]) -> list[tuple[str, str]]:
        """Convert our Message objects to LangChain's (role, content) tuples."""
        return [(m.role, m.content) for m in messages]

    def _wrap_provider_error(self, exc: Exception) -> ProviderError:
        """Wrap a provider error with a shorter message."""

        details = shorten(str(exc), width=MAX_ERROR_LENGTH, placeholder="...")
        return ProviderError(f"{self.name} request failed: {details}")

    async def generate(self, messages: Sequence[Message]) -> str:
        try:
            reply = await self._model.ainvoke(self._to_lc(messages))
        except Exception as exc:
            raise self._wrap_provider_error(exc) from exc
        return reply.text

    async def stream(self, messages: Sequence[Message]) -> AsyncIterator[str]:
        try:
            async for chunk in self._model.astream(self._to_lc(messages)):
                if chunk.text:
                    yield chunk.text
        except Exception as exc:
            raise self._wrap_provider_error(exc) from exc
