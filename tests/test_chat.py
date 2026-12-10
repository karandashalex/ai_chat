import pytest

from ai_chat.chat import Chat
from ai_chat.models import Message
from tests.fakes import FakeProvider


async def test_send_returns_reply_and_stores_history() -> None:
    chat = Chat(FakeProvider(reply="hello"))

    reply = await chat.send("hi")

    assert reply == "hello"
    assert chat.history == (
        Message("user", "hi"),
        Message("assistant", "hello"),
    )


async def test_system_prompt_is_sent_first() -> None:
    provider = FakeProvider()
    chat = Chat(provider, system_prompt="Be brief")

    await chat.send("hi")

    assert provider.received[0][0] == Message("system", "Be brief")


async def test_history_is_sent_on_next_message() -> None:
    provider = FakeProvider(reply="a1")
    chat = Chat(provider)

    await chat.send("q1")
    await chat.send("q2")

    assert [m.content for m in provider.received[1]] == ["q1", "a1", "q2"]


async def test_switch_provider_keeps_history() -> None:
    first = FakeProvider(name="first", reply="from first")
    second = FakeProvider(name="second", reply="from second")
    chat = Chat(first)
    await chat.send("q1")

    chat.switch_provider(second)
    reply = await chat.send("q2")

    assert chat.provider_name == "second"
    assert reply == "from second"
    assert [m.content for m in second.received[0]] == ["q1", "from first", "q2"]


async def test_failed_send_does_not_change_history() -> None:
    chat = Chat(FakeProvider(fail=True))

    with pytest.raises(RuntimeError):
        await chat.send("hi")

    assert chat.history == ()
