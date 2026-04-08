from django.db import models

from core.enums import PaymentMethod, PaymentStatus
from core.models import BaseModel


class PaymentOrder(BaseModel):
    payment_code = models.CharField(max_length=50, unique=True)

    booking = models.ForeignKey("bookings.Booking", on_delete=models.PROTECT, related_name="payment_orders")

    method = models.CharField(max_length=30, choices=PaymentMethod.choices)
    status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.INITIATED)

    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default="VND")

    provider = models.CharField(max_length=50)
    provider_order_id = models.CharField(max_length=100, blank=True, null=True)
    provider_transaction_id = models.CharField(max_length=100, blank=True, null=True)

    idempotency_key = models.CharField(max_length=100, blank=True, null=True)

    initiated_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    failed_at = models.DateTimeField(null=True, blank=True)

    raw_response = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "payment_orders"
        indexes = [
            models.Index(fields=["booking", "status"], name="idx_payment_booking_status"),
            models.Index(fields=["provider", "provider_order_id"], name="idx_payment_provider_order"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "provider_order_id"],
                condition=~models.Q(provider_order_id__isnull=True) & ~models.Q(provider_order_id=""),
                name="uniq_provider_order_id",
            ),
            models.UniqueConstraint(
                fields=["booking", "idempotency_key"],
                condition=~models.Q(idempotency_key__isnull=True) & ~models.Q(idempotency_key=""),
                name="uniq_payment_booking_idempotency_key",
            ),
        ]


class PaymentWebhookLog(BaseModel):
    provider = models.CharField(max_length=50)
    event_id = models.CharField(max_length=100)
    event_type = models.CharField(max_length=100, blank=True, null=True)

    signature_valid = models.BooleanField(default=False)
    processed = models.BooleanField(default=False)
    processed_at = models.DateTimeField(null=True, blank=True)

    payload = models.JSONField()
    headers = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "payment_webhook_logs"
        constraints = [
            models.UniqueConstraint(fields=["provider", "event_id"], name="uniq_payment_webhook_event"),
        ]
