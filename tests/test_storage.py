from uuid import uuid4

import pytest

from ai_chat.errors import ConversationNotFoundError
from ai_chat.models import Message
from ai_chat.storage.in_memory_store import InMemoryStore


def test_create_and_get() -> None:
    store = InMemoryStore()
    conversation_id = uuid4()

    store.create(conversation_id, "Be brief")

    conversation = store.get(conversation_id)
    assert conversation.id == conversation_id
    assert conversation.system_prompt == "Be brief"
    assert conversation.messages == []


def test_append_adds_all_messages_in_order() -> None:
    store = InMemoryStore()
    conversation_id = uuid4()
    store.create(conversation_id)

    store.append(conversation_id, [Message("user", "q"), Message("assistant", "a")])

    assert store.get(conversation_id).messages == [
        Message("user", "q"),
        Message("assistant", "a"),
    ]


def test_conversations_do_not_share_history() -> None:
    store = InMemoryStore()
    first, second = uuid4(), uuid4()
    store.create(first)
    store.create(second)

    store.append(first, [Message("user", "only in first")])

    assert store.get(second).messages == []


def test_delete_removes_conversation() -> None:
    store = InMemoryStore()
    conversation_id = uuid4()
    store.create(conversation_id)

    store.delete(conversation_id)

    with pytest.raises(ConversationNotFoundError):
        store.get(conversation_id)


@pytest.mark.parametrize("method", ["get", "delete"])
def test_unknown_id_raises(method: str) -> None:
    store = InMemoryStore()

    with pytest.raises(ConversationNotFoundError):
        getattr(store, method)(uuid4())


def test_append_to_unknown_id_raises() -> None:
    with pytest.raises(ConversationNotFoundError):
        InMemoryStore().append(uuid4(), [Message("user", "q")])
