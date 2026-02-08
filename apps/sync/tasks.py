from celery import shared_task
from apps.sync.services.chat_sync import ChatSyncService


@shared_task(
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 10},
)
def sync_chats_task(source: str = "instagram"):
    """
    Таска для синхронизации чатов
    """
    ChatSyncService().sync(source)
