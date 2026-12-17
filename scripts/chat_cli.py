"""Interactive console chat with streamed replies.

Usage:
    poetry run python scripts/chat_cli.py [provider]    (default: groq)

Commands: /switch <provider>, /new, /resume <id>, /quit
Conversations live in memory, so /resume works only within this process.
"""

import asyncio
import contextlib
import sys
from uuid import UUID

from dotenv import find_dotenv, load_dotenv

from ai_chat.chat import Chat
from ai_chat.config import Settings
from ai_chat.errors import ChatError
from ai_chat.providers import create_provider
from ai_chat.storage.in_memory_store import InMemoryStore

HELP = "Commands: /switch <provider>, /new, /resume <id>, /quit"


async def main() -> None:
    load_dotenv(find_dotenv())
    settings = Settings()
    chat = Chat(InMemoryStore())
    provider_name = sys.argv[1] if len(sys.argv) > 1 else "groq"
    provider = create_provider(provider_name, settings)
    conversation_id = chat.create_conversation()
    print(f"Chatting with {provider.name} (conversation {conversation_id}). {HELP}")

    while True:
        text = input("you> ").strip()
        if text == "/quit":
            break
        command, _, argument = text.partition(" ")
        try:
            if command == "/switch" and argument:
                provider = create_provider(argument.strip(), settings)
                print(f"Switched to {provider.name}")
            elif command == "/new":
                conversation_id = chat.create_conversation()
                print(f"New conversation {conversation_id}")
            elif command == "/resume" and argument:
                resumed = UUID(argument.strip())
                chat.history(resumed)  # raises if the conversation is unknown
                conversation_id = resumed
                print(f"Resumed {conversation_id}")
            elif text.startswith("/"):
                print(HELP)
            elif text:
                print(f"{provider.name}> ", end="", flush=True)
                try:
                    async for chunk in chat.stream(conversation_id, text, provider):
                        print(chunk, end="", flush=True)
                finally:
                    print()
        except ValueError:
            print("error: not a valid conversation id")
        except ChatError as exc:
            print(f"error: {exc}")


if __name__ == "__main__":
    with contextlib.suppress(KeyboardInterrupt, EOFError):
        asyncio.run(main())
