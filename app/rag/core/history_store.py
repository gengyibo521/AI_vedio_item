"""
文件历史存储管理
"""
from typing import Sequence
from langchain_core.chat_history import BaseChatMessageHistory
import json
import os
from langchain_core.messages import messages_from_dict, message_to_dict, BaseMessage


class FileChatMessageHistory(BaseChatMessageHistory):

    def __init__(self, session_id: str, storage_path: str = "history_storage"):
        self.storage_path = storage_path
        self.session_id = session_id

    @property
    def messages(self) -> list[BaseMessage]:
        try:
            file_path = os.path.join(self.storage_path, f"{self.session_id}.json")
            with open(file_path, "r", encoding="utf-8") as f:
                messages_data = json.load(f)
            return messages_from_dict(messages_data)
        except FileNotFoundError:
            return []

    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
        all_messages = list(self.messages)  # Existing messages
        all_messages.extend(messages)  # Add new messages

        serialized = [message_to_dict(message) for message in all_messages]
        file_path = os.path.join(self.storage_path, f"{self.session_id}.json")
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(serialized, f, ensure_ascii=False)

    def clear(self) -> None:
        file_path = os.path.join(self.storage_path, f"{self.session_id}.json")
        if os.path.exists(file_path):
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump([], f)


def get_history_store(session_id: str) -> FileChatMessageHistory:
    """Get a chat message history store for a given session ID."""
    from app.rag.core.config import PROJECT_ROOT
    storage_path = os.path.join(PROJECT_ROOT, 'data', 'chat_history')
    return FileChatMessageHistory(
        storage_path=storage_path,
        session_id=session_id,
    )
