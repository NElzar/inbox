from apps.sync.models import Deal, ChatSyncState
from apps.sync.services.external_api import ExternalAPIClient
from apps.sync.services.customer_sync import CustomerService
from apps.infrastructure.dynamodb import MessageStore


class ChatSyncService:

    def __init__(self):
        self.api = ExternalAPIClient()
        self.customers = CustomerService()
        self.messages = MessageStore()

    def sync(self, source: str) -> None:
        state = self._acquire_state(source)

        try:
            self._sync_loop(state)
        finally:
            self._release_state(state)

    def _sync_loop(self, state: ChatSyncState) -> None:
        cursor = state.cursor

        while True:
            response = self.api.get_chats(cursor)

            for chat in response.items:
                if self._should_stop(chat, state):
                    return

                self._sync_single_chat(chat)

                state.last_seen_chat_id = chat.id
                state.save(update_fields=["last_seen_chat_id"])

            cursor = response.next_cursor
            state.cursor = cursor
            state.save(update_fields=["cursor"])

            if not cursor:
                return

    def _should_stop(self, chat, state: ChatSyncState) -> bool:
        """
        Повторный запуск:
        - если чат уже есть
        - и last_message_id совпадает
        считаем что дальше изменений нет
        """
        deal = Deal.objects.filter(external_id=chat.id).first()
        if not deal:
            return False

        return deal.last_message_id == chat.last_message.id

    def _sync_single_chat(self, chat) -> None:
        """
        Алгоритм:
        1. Убедиться, что клиент есть
        2. Забрать ВСЕ сообщения чата
        3. Сохранить их в DDB (идемпотентно)
        4. Посчитать, сколько реально новых
        5. Одним SQL апдейтом:
           - last_message_*
           - total_messages += N
        """

        customer = self.customers.get_or_create_customer(chat.customer_id)

        new_messages_count = 0
        last_message = None

        cursor = None

        while True:
            response = self.api.get_chat_messages(
                chat_id=chat.id,
                cursor=cursor,
            )

            for message in response.items:
                saved = self.messages.put_message({
                    "chat_id": chat.id,
                    "message_id": message.id,
                    "text": message.text,
                    "created_at": message.created_at,
                })

                if saved:
                    # тут можно сделать лучше, сделать инкриментацию через сервисы
                    Deal.objects.update_or_create(
                        external_id=chat.id,
                        defaults={
                            "customer": customer,
                            "last_message_id": message.id,
                            "last_message_at": message.created_at,
                        },
                    )

                    Deal.objects.filter(
                        external_id=chat.id
                    ).update(
                        total_messages=F("total_messages") + 1
                    )

                last_message = message

            cursor = response.next_cursor
            if not cursor:
                break


    def _acquire_state(self, source: str) -> ChatSyncState:
        """
        Захватывает состояние синхронизации и ставит soft-lock.
        """

        with transaction.atomic():
            state, created = (
                ChatSyncState.objects
                .select_for_update()
                .get_or_create(
                    source=source,
                    defaults={
                        "is_running": False,
                    },
                )
            )

            if state.is_running:
                raise RuntimeError(
                    f"Chat sync already running for source='{source}'"
                )

            state.is_running = True
            state.started_at = timezone.now()
            state.save(update_fields=["is_running", "started_at"])

            return state