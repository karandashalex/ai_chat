"""Exceptions raised by the chat package."""


class ChatError(Exception):
    """Base class for all errors of this package."""


class ProviderError(ChatError):
    """An LLM provider failed to handle a request."""


class UnknownProviderError(ProviderError):
    """The requested provider name is not supported."""


class ProviderNotConfiguredError(ProviderError):
    """The provider is supported but its API key is not set."""


class ConversationNotFoundError(ChatError):
    """The requested conversation does not exist."""
