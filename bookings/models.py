from django.conf import settings
from django.db import models

from core.enums import BookingStatus, HoldStatus, PassengerType
from core.models import BaseModel


class SeatHold(BaseModel):
    hold_code = models.CharField(max_length=50, unique=True)

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="seat_holds")
    trip = models.ForeignKey("trips.Trip", on_delete=models.PROTECT, related_name="seat_holds")

    status = models.CharField(max_length=20, choices=HoldStatus.choices, default=HoldStatus.ACTIVE)

    expires_at = models.DateTimeField()
    consumed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    idempotency_key = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = "booking_seat_holds"
        indexes = [
            models.Index(fields=["user", "status"], name="idx_hold_user_status"),
            models.Index(fields=["trip", "status"], name="idx_hold_trip_status"),
            models.Index(fields=["expires_at"], name="idx_hold_expires_at"),
        ]


class SeatHoldItem(BaseModel):
    hold = models.ForeignKey("bookings.SeatHold", on_delete=models.CASCADE, related_name="items")
    trip_seat_inventory = models.ForeignKey(
        "trips.TripSeatInventory",
        on_delete=models.PROTECT,
        related_name="hold_items",
    )

    seat_price = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default="VND")

    class Meta:
        db_table = "booking_seat_hold_items"
        constraints = [
            models.UniqueConstraint(fields=["hold", "trip_seat_inventory"], name="uniq_inventory_per_hold"),
        ]


class Booking(BaseModel):
    booking_code = models.CharField(max_length=50, unique=True)

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings")
    trip = models.ForeignKey("trips.Trip", on_delete=models.PROTECT, related_name="bookings")
    seat_hold = models.OneToOneField(
        "bookings.SeatHold",
        on_delete=models.PROTECT,
        related_name="booking",
        null=True,
        blank=True,
    )

    status = models.CharField(max_length=30, choices=BookingStatus.choices, default=BookingStatus.CREATED)

    passenger_count = models.PositiveIntegerField(default=1)

    subtotal_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    fee_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(max_length=10, default="VND")

    expires_at = models.DateTimeField(null=True, blank=True)

    idempotency_key = models.CharField(max_length=100, blank=True, null=True)
    version = models.PositiveIntegerField(default=1)

    payment_succeeded_at = models.DateTimeField(null=True, blank=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)
    ticketed_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "booking_bookings"
        indexes = [
            models.Index(fields=["user", "created_at"], name="idx_booking_user_created"),
            models.Index(fields=["status", "expires_at"], name="idx_booking_status_expires"),
            models.Index(fields=["trip", "status"], name="idx_booking_trip_status"),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "idempotency_key"],
                condition=~models.Q(idempotency_key__isnull=True) & ~models.Q(idempotency_key=""),
                name="uniq_booking_user_idempotency_key",
            ),
        ]


class BookingPassenger(BaseModel):
    booking = models.ForeignKey("bookings.Booking", on_delete=models.CASCADE, related_name="passengers")

    passenger_type = models.CharField(max_length=20, choices=PassengerType.choices)
    full_name = models.CharField(max_length=255)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=20, blank=True, null=True)

    document_type = models.CharField(max_length=50, blank=True, null=True)
    document_number = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = "booking_passengers"


class BookingSeat(BaseModel):
    booking = models.ForeignKey("bookings.Booking", on_delete=models.CASCADE, related_name="booking_seats")
    booking_passenger = models.ForeignKey(
        "bookings.BookingPassenger",
        on_delete=models.PROTECT,
        related_name="booking_seats",
        null=True,
        blank=True,
    )

    trip_seat_inventory = models.ForeignKey(
        "trips.TripSeatInventory",
        on_delete=models.PROTECT,
        related_name="booking_seats",
    )

    seat_number = models.CharField(max_length=20)
    coach = models.CharField(max_length=20, blank=True, null=True)
    seat_class = models.CharField(max_length=30)

    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default="VND")

    class Meta:
        db_table = "booking_seats"
        constraints = [
            models.UniqueConstraint(fields=["booking", "trip_seat_inventory"], name="uniq_inventory_per_booking"),
        ]
