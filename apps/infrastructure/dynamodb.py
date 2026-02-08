from typing import TypedDict
from datetime import datetime


class MessageItem(TypedDict):
    chat_id: str
    message_id: str
    text: str
    created_at: datetime


class MessageStore:
    """
    Класс ДимнамоДБ
    """

    def put_message(self, item: MessageItem) -> None:
        """
        """
        ...
