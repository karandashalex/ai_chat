"""Core data types shared by the chat and the providers."""

from dataclasses import dataclass
from typing import Literal

Role = Literal["system", "user", "assistant"]


@dataclass(frozen=True)
class Message:
    """A single chat message."""

    role: Role
    content: str
