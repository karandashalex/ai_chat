from uuid import uuid4

import pytest

from ai_chat.chat import Chat
from ai_chat.errors import ConversationNotFoundError
from ai_chat.models import Message
from ai_chat.storage.in_memory_store import InMemoryStore
from tests.fakes import FakeProvider


def make_chat() -> Chat:
    return Chat(InMemoryStore())


async def test_send_returns_reply_and_stores_history() -> None:
    chat = make_chat()
    conversation_id = chat.create_conversation()

    reply = await chat.send(conversation_id, "hi", FakeProvider(reply="hello"))

    assert reply == "hello"
    assert chat.history(conversation_id) == [
        Message("user", "hi"),
        Message("assistant", "hello"),
    ]


async def test_system_prompt_is_sent_first() -> None:
    chat = make_chat()
    provider = FakeProvider()
    conversation_id = chat.create_conversation("Be brief")

    await chat.send(conversation_id, "hi", provider)

    assert provider.received[0][0] == Message("system", "Be brief")


async def test_history_is_sent_on_next_message() -> None:
    chat = make_chat()
    provider = FakeProvider(reply="a1")
    conversation_id = chat.create_conversation()

    await chat.send(conversation_id, "q1", provider)
    await chat.send(conversation_id, "q2", provider)

    assert [m.content for m in provider.received[1]] == ["q1", "a1", "q2"]


async def test_provider_can_change_between_messages() -> None:
    chat = make_chat()
    first = FakeProvider(name="first", reply="from first")
    second = FakeProvider(name="second", reply="from second")
    conversation_id = chat.create_conversation()
    await chat.send(conversation_id, "q1", first)

    reply = await chat.send(conversation_id, "q2", second)

    assert reply == "from second"
    assert [m.content for m in second.received[0]] == ["q1", "from first", "q2"]


async def test_conversations_do_not_share_history() -> None:
    chat = make_chat()
    provider = FakeProvider()
    first = chat.create_conversation()
    second = chat.create_conversation()

    await chat.send(first, "only in first", provider)

    assert chat.history(second) == []


async def test_failed_send_does_not_change_history() -> None:
    chat = make_chat()
    conversation_id = chat.create_conversation()

    with pytest.raises(RuntimeError):
        await chat.send(conversation_id, "hi", FakeProvider(fail=True))

    assert chat.history(conversation_id) == []


async def test_send_to_unknown_conversation_raises() -> None:
    chat = make_chat()

    with pytest.raises(ConversationNotFoundError):
        await chat.send(uuid4(), "hi", FakeProvider())


async def test_stream_yields_chunks_and_saves_full_reply() -> None:
    chat = make_chat()
    conversation_id = chat.create_conversation()

    chunks = [
        c
        async for c in chat.stream(
            conversation_id, "hi", FakeProvider(reply="one two three")
        )
    ]

    assert chunks == ["one", " two", " three"]
    assert chat.history(conversation_id) == [
        Message("user", "hi"),
        Message("assistant", "one two three"),
    ]


async def test_failed_stream_saves_nothing() -> None:
    chat = make_chat()
    conversation_id = chat.create_conversation()
    provider = FakeProvider(reply="one two three", fail_mid_stream=True)
    received: list[str] = []

    with pytest.raises(RuntimeError):
        async for chunk in chat.stream(conversation_id, "hi", provider):
            received.append(chunk)

    assert received == ["one"]  # the partial reply was shown but not saved
    assert chat.history(conversation_id) == []


async def test_abandoned_stream_saves_nothing() -> None:
    chat = make_chat()
    conversation_id = chat.create_conversation()
    stream = chat.stream(conversation_id, "hi", FakeProvider(reply="one two three"))

    await anext(stream)
    await stream.aclose()

    assert chat.history(conversation_id) == []
