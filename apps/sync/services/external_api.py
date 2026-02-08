from typing import Optional
from .types import ChatListResponse


class ExternalAPIClient:
    """
    Здесь нет спеуиально реализации чтобы сэкономить время, будем считать что может падать, таймауться и отдавать дубли

    """

    def get_chats(self, cursor: Optional[str]) -> ChatListResponse:
        ...

    def get_customer(self, customer_id: str) -> dict:
        ...
