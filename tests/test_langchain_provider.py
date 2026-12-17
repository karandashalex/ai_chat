from collections.abc import AsyncIterator
from typing import Any

import pytest
from langchain_core.language_models import FakeListChatModel
from langchain_core.messages import AIMessageChunk
from langchain_core.outputs import ChatGenerationChunk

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


class StreamBreaksModel(FakeListChatModel):
    async def _astream(self, *args: Any, **kwargs: Any) -> AsyncIterator[Any]:
        yield ChatGenerationChunk(message=AIMessageChunk(content="par"))
        raise RuntimeError("stream broke")


async def test_stream_yields_text_chunks() -> None:
    provider = LangChainProvider("fake", FakeListChatModel(responses=["abc"]))

    chunks = [c async for c in provider.stream([Message("user", "hi")])]

    assert "".join(chunks) == "abc"


async def test_stream_wraps_errors_raised_mid_stream() -> None:
    provider = LangChainProvider("fake", StreamBreaksModel(responses=["unused"]))
    received: list[str] = []

    with pytest.raises(ProviderError, match="fake request failed") as exc_info:
        async for chunk in provider.stream([Message("user", "hi")]):
            received.append(chunk)

    assert received == ["par"]
    assert isinstance(exc_info.value.__cause__, RuntimeError)
