"""Send one prompt to every configured provider and print the answers.

Usage:
    poetry run python scripts/compare_providers.py "Explain recursion in one sentence"
"""

import asyncio
import sys

from dotenv import find_dotenv, load_dotenv

from ai_chat.chat import Chat
from ai_chat.config import Settings
from ai_chat.errors import ChatError
from ai_chat.providers import available_providers, create_provider


async def main() -> None:
    load_dotenv(find_dotenv())
    settings = Settings()
    prompt = sys.argv[1]

    for name in available_providers(settings):
        try:
            answer = await Chat(create_provider(name, settings)).send(prompt)
        except ChatError as exc:
            answer = f"error: {exc}"
        print(f"--- {name} ---\n{answer}\n")


if __name__ == "__main__":
    asyncio.run(main())
