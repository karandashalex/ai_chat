"""Gemini provider."""

from langchain_google_genai import ChatGoogleGenerativeAI

from ai_chat.config import Settings
from ai_chat.errors import ProviderNotConfiguredError
from ai_chat.providers.langchain_provider import LangChainProvider


class GeminiProvider(LangChainProvider):
    @staticmethod
    def is_configured(settings: Settings) -> bool:
        return settings.google_api_key is not None

    def __init__(self, settings: Settings) -> None:
        if not self.is_configured(settings):
            raise ProviderNotConfiguredError("GOOGLE_API_KEY is not set")
        model = ChatGoogleGenerativeAI(
            model=settings.gemini_model, api_key=settings.google_api_key
        )
        super().__init__("gemini", model)
