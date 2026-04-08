from django.db import models

from core.enums import TicketStatus
from core.models import BaseModel


class Ticket(BaseModel):
    booking = models.ForeignKey("bookings.Booking", on_delete=models.PROTECT, related_name="tickets")
    booking_seat = models.ForeignKey(
        "bookings.BookingSeat",
        on_delete=models.PROTECT,
        related_name="tickets",
        null=True,
        blank=True,
    )

    ticket_number = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=TicketStatus.choices, default=TicketStatus.PENDING)

    issued_at = models.DateTimeField(null=True, blank=True)
    provider_ticket_ref = models.CharField(max_length=100, blank=True, null=True)
    qr_code = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = "ticket_tickets"
        indexes = [
            models.Index(fields=["booking", "status"], name="idx_ticket_booking_status"),
        ]
