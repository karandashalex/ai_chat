"""Application settings read from environment variables.

Loading a `.env` file is the job of the entry point (script or app), not of this
package: call `dotenv.load_dotenv(dotenv.find_dotenv())` before `Settings()`.
"""

from pydantic import SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """API keys and default models. A provider is usable only if its key is set."""

    groq_api_key: SecretStr | None = None
    google_api_key: SecretStr | None = None

    groq_model: str = "openai/gpt-oss-120b"
    gemini_model: str = "gemini-flash-latest"
