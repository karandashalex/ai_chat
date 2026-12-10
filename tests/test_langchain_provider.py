from typing import Any

import pytest
from langchain_core.language_models import FakeListChatModel

from ai_chat.errors import ProviderError
from ai_chat.models import Message
from ai_chat.providers.langchain_provider import LangChainProvider


class BrokenModel(FakeListChatModel):
    error: str = "boom"

    async def _agenerate(self, *args: Any, **kwargs: Any) -> Any:
        raise RuntimeError(self.error)


async def test_generate_returns_reply_text() -> None:
    provider = LangChainProvider("fake", FakeListChatModel(responses=["hello"]))

    reply = await provider.generate([Message("user", "hi")])

    assert reply == "hello"


async def test_generate_wraps_model_errors() -> None:
    provider = LangChainProvider("fake", BrokenModel(responses=["unused"]))

    with pytest.raises(ProviderError, match="fake request failed"):
        await provider.generate([Message("user", "hi")])


async def test_generate_shortens_long_error_messages() -> None:
    model = BrokenModel(responses=["unused"], error="word " * 500)
    provider = LangChainProvider("fake", model)

    with pytest.raises(ProviderError) as exc_info:
        await provider.generate([Message("user", "hi")])

    assert len(str(exc_info.value)) < 250
    assert isinstance(exc_info.value.__cause__, RuntimeError)
