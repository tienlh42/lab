from django.db import models
from django.utils import timezone

from core.enums import EventStatus
from core.models import BaseModel


class OutboxEvent(BaseModel):
    aggregate_type = models.CharField(max_length=100)
    aggregate_id = models.UUIDField()

    event_type = models.CharField(max_length=100)
    payload = models.JSONField()

    status = models.CharField(max_length=20, choices=EventStatus.choices, default=EventStatus.PENDING)
    retry_count = models.PositiveIntegerField(default=0)
    available_at = models.DateTimeField(default=timezone.now)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "integration_outbox_events"
        indexes = [
            models.Index(fields=["status", "available_at"], name="idx_outbox_status_available"),
        ]


class InboxEvent(BaseModel):
    consumer_name = models.CharField(max_length=100)
    event_id = models.UUIDField()
    event_type = models.CharField(max_length=100)

    status = models.CharField(max_length=20, choices=EventStatus.choices, default=EventStatus.PENDING)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "integration_inbox_events"
        constraints = [
            models.UniqueConstraint(fields=["consumer_name", "event_id"], name="uniq_consumer_event"),
        ]
