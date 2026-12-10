import pytest
from pydantic import SecretStr

from ai_chat.config import Settings
from ai_chat.errors import ProviderNotConfiguredError, UnknownProviderError
from ai_chat.providers import available_providers, create_provider


def make_settings(groq: str | None = None, google: str | None = None) -> Settings:
    """Settings with explicit keys; they override the real environment."""
    return Settings(
        groq_api_key=SecretStr(groq) if groq else None,
        google_api_key=SecretStr(google) if google else None,
    )


def test_available_providers_only_with_keys() -> None:
    assert available_providers(make_settings()) == []
    assert available_providers(make_settings(groq="k")) == ["groq"]
    assert available_providers(make_settings(groq="k", google="k")) == [
        "groq",
        "gemini",
    ]


@pytest.mark.parametrize("name", ["groq", "gemini"])
def test_create_provider_with_key(name: str) -> None:
    provider = create_provider(name, make_settings(groq="k", google="k"))

    assert provider.name == name


def test_create_provider_without_key() -> None:
    with pytest.raises(ProviderNotConfiguredError):
        create_provider("groq", make_settings())


def test_create_unknown_provider() -> None:
    with pytest.raises(UnknownProviderError):
        create_provider("nope", make_settings())
