"""Groq provider."""

from langchain_groq import ChatGroq

from ai_chat.config import Settings
from ai_chat.errors import ProviderNotConfiguredError
from ai_chat.providers.langchain_provider import LangChainProvider


class GroqProvider(LangChainProvider):
    @staticmethod
    def is_configured(settings: Settings) -> bool:
        return settings.groq_api_key is not None

    def __init__(self, settings: Settings) -> None:
        if not self.is_configured(settings):
            raise ProviderNotConfiguredError("GROQ_API_KEY is not set")
        model = ChatGroq(model=settings.groq_model, api_key=settings.groq_api_key)
        super().__init__("groq", model)
