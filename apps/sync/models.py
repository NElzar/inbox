from django.db import models
from django.utils import timezone


class Customer(models.Model):
    id = models.CharField(primary_key=True, max_length=64)
    name = models.CharField(max_length=255)
    avatar_url = models.URLField(null=True)
    avatar_s3_key = models.CharField(null=True, max_length=512)

    created_at = models.DateTimeField(default=timezone.now)


class Deal(models.Model):

    external_id = models.CharField(primary_key=True, max_length=64)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)

    last_message_id = models.CharField(max_length=64)
    last_message_at = models.DateTimeField()

    total_messages = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)


class ChatSyncState(models.Model):
    source = models.CharField(
        primary_key=True,
        max_length=32,
    )

    cursor = models.CharField(
        max_length=255,
        null=True,
        blank=True,
    )

    last_seen_chat_id = models.CharField(
        max_length=64,
        null=True,
        blank=True,
    )

    max_date = models.DateTimeField(
        null=True,
        blank=True,
    )

    is_running = models.BooleanField(
        default=False,
    )

    updated_at = models.DateTimeField(auto_now=True)

    started_at = models.DateTimeField(
        null=True,
        blank=True,
    )
