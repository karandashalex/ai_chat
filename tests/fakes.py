"""Test doubles."""

from collections.abc import Sequence

from ai_chat.models import Message


class FakeProvider:
    """Provider that returns a fixed reply and records what it was sent."""

    def __init__(
        self, name: str = "fake", reply: str = "ok", fail: bool = False
    ) -> None:
        self.name = name
        self.reply = reply
        self.fail = fail
        self.received: list[Sequence[Message]] = []

    async def generate(self, messages: Sequence[Message]) -> str:
        self.received.append(list(messages))
        if self.fail:
            raise RuntimeError("provider is down")
        return self.reply
