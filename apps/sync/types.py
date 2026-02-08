from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List


@dataclass
class LastMessageDTO:
    id: str
    text: str
    created_at: datetime


@dataclass
class ChatDTO:
    id: str
    customer_id: str
    last_message: LastMessageDTO


@dataclass
class ChatListResponse:
    items: List[ChatDTO]
    next_cursor: Optional[str]
