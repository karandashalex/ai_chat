"""Maps provider names to provider classes.

To add a provider: create its class in a new module and add it to `PROVIDERS`.
A provider class is created from settings (`GroqProvider(settings)`) and has
a static `is_configured(settings)` check.
"""

from typing import Protocol

from ai_chat.config import Settings
from ai_chat.errors import UnknownProviderError
from ai_chat.providers.base import LLMProvider
from ai_chat.providers.gemini import GeminiProvider
from ai_chat.providers.groq import GroqProvider


class ProviderClass(Protocol):
    """What the registry expects from a provider class."""

    def __call__(self, settings: Settings) -> LLMProvider: ...

    @staticmethod
    def is_configured(settings: Settings) -> bool: ...


PROVIDERS: dict[str, ProviderClass] = {
    "groq": GroqProvider,
    "gemini": GeminiProvider,
}


def create_provider(name: str, settings: Settings) -> LLMProvider:
    """Create a provider by name.

    Raises:
        UnknownProviderError: the name is not supported.
        ProviderNotConfiguredError: the API key for this provider is not set.
    """
    provider_class = PROVIDERS.get(name)
    if provider_class is None:
        supported = ", ".join(PROVIDERS)
        raise UnknownProviderError(f"Unknown provider '{name}'. Supported: {supported}")
    return provider_class(settings)


def available_providers(settings: Settings) -> list[str]:
    """Return names of providers whose API key is set."""
    return [
        name
        for name, provider_class in PROVIDERS.items()
        if provider_class.is_configured(settings)
    ]
