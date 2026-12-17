"""Core data types shared by the chat and the providers."""

import uuid
from dataclasses import dataclass, field
from typing import Literal

Role = Literal["system", "user", "assistant"]


@dataclass(frozen=True)
class Message:
    """A single chat message."""

    role: Role
    content: str


@dataclass
class Conversation:
    """A conversation: its system prompt and the exchanged messages."""

    id: uuid.UUID
    system_prompt: str | None = None
    messages: list[Message] = field(default_factory=list)
