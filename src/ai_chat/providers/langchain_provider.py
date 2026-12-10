"""Base provider that talks to any LangChain chat model."""

from collections.abc import Sequence
from textwrap import shorten

from langchain_core.language_models import BaseChatModel

from ai_chat.errors import ProviderError
from ai_chat.models import Message

MAX_ERROR_LENGTH = 200


class LangChainProvider:
    """Sends our messages to a LangChain chat model and returns the reply text.

    Concrete providers (Groq, Gemini) only create the model and pass it here.
    """

    def __init__(self, name: str, model: BaseChatModel) -> None:
        self.name = name
        self._model = model

    async def generate(self, messages: Sequence[Message]) -> str:
        lc_messages = [(m.role, m.content) for m in messages]
        try:
            reply = await self._model.ainvoke(lc_messages)
        except Exception as exc:
            # Provider errors can be huge JSON dumps; the original stays in `__cause__`.
            details = shorten(str(exc), width=MAX_ERROR_LENGTH, placeholder="...")
            raise ProviderError(f"{self.name} request failed: {details}") from exc
        return reply.text
