"""Test doubles."""

from collections.abc import AsyncIterator, Sequence

from ai_chat.models import Message


class FakeProvider:
    """Provider that returns a fixed reply and records what it was sent.

    `fail` breaks every call; `fail_mid_stream` yields the first chunk of a
    stream and then breaks.
    """

    def __init__(
        self,
        name: str = "fake",
        reply: str = "ok",
        fail: bool = False,
        fail_mid_stream: bool = False,
    ) -> None:
        self.name = name
        self.reply = reply
        self.fail = fail
        self.fail_mid_stream = fail_mid_stream
        self.received: list[Sequence[Message]] = []

    async def generate(self, messages: Sequence[Message]) -> str:
        self.received.append(list(messages))
        if self.fail:
            raise RuntimeError("provider is down")
        return self.reply

    async def stream(self, messages: Sequence[Message]) -> AsyncIterator[str]:
        self.received.append(list(messages))
        if self.fail:
            raise RuntimeError("provider is down")
        for index, word in enumerate(self.reply.split(" ")):
            if self.fail_mid_stream and index == 1:
                raise RuntimeError("stream broke")
            yield word if index == 0 else f" {word}"
