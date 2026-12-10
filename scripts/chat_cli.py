"""Interactive console chat.

Usage:
    poetry run python scripts/chat_cli.py [provider]    (default: groq)

Commands: /switch <provider>, /quit
"""

import asyncio
import contextlib
import sys

from dotenv import find_dotenv, load_dotenv

from ai_chat.chat import Chat
from ai_chat.config import Settings
from ai_chat.errors import ChatError
from ai_chat.providers import create_provider


async def main() -> None:
    load_dotenv(find_dotenv())
    settings = Settings()
    chat = Chat(create_provider(sys.argv[1] if len(sys.argv) > 1 else "groq", settings))
    print(f"Chatting with {chat.provider_name}. Commands: /switch <provider>, /quit")

    while True:
        text = input("you> ").strip()
        if text == "/quit":
            break
        try:
            if text.startswith("/switch "):
                chat.switch_provider(create_provider(text.split()[1], settings))
                print(f"Switched to {chat.provider_name}")
            elif text:
                print(f"{chat.provider_name}> {await chat.send(text)}")
        except ChatError as exc:
            print(f"error: {exc}")


if __name__ == "__main__":
    with contextlib.suppress(KeyboardInterrupt, EOFError):
        asyncio.run(main())
