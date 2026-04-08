from django.db import models

from core.enums import InventoryStatus, SeatClass, TransportType, TripStatus
from core.models import BaseModel


class Trip(BaseModel):
    trip_code = models.CharField(max_length=50, unique=True)
    transport_type = models.CharField(max_length=20, choices=TransportType.choices)

    carrier = models.ForeignKey("catalog.Carrier", on_delete=models.PROTECT, related_name="trips")
    vehicle = models.ForeignKey("catalog.Vehicle", on_delete=models.PROTECT, related_name="trips")

    origin = models.ForeignKey("catalog.Place", on_delete=models.PROTECT, related_name="departing_trips")
    destination = models.ForeignKey("catalog.Place", on_delete=models.PROTECT, related_name="arriving_trips")

    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()

    status = models.CharField(max_length=20, choices=TripStatus.choices, default=TripStatus.DRAFT)

    currency = models.CharField(max_length=10, default="VND")
    base_price = models.DecimalField(max_digits=12, decimal_places=2)

    version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "trip_trips"
        indexes = [
            models.Index(fields=["origin", "destination", "departure_time"], name="idx_trip_search"),
            models.Index(fields=["status", "departure_time"], name="idx_trip_status_departure"),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(arrival_time__gt=models.F("departure_time")),
                name="trip_arrival_after_departure",
            ),
        ]


class Seat(BaseModel):
    vehicle = models.ForeignKey("catalog.Vehicle", on_delete=models.CASCADE, related_name="seats")
    seat_number = models.CharField(max_length=20)
    coach = models.CharField(max_length=20, blank=True, null=True)
    seat_class = models.CharField(max_length=30, choices=SeatClass.choices)

    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "trip_seats"
        constraints = [
            models.UniqueConstraint(fields=["vehicle", "coach", "seat_number"], name="uniq_seat_per_vehicle"),
        ]
        indexes = [
            models.Index(fields=["vehicle", "seat_class"], name="idx_seat_vehicle_class"),
        ]


class TripSeatInventory(BaseModel):
    trip = models.ForeignKey("trips.Trip", on_delete=models.CASCADE, related_name="seat_inventories")
    seat = models.ForeignKey("trips.Seat", on_delete=models.PROTECT, related_name="trip_inventories")

    status = models.CharField(max_length=20, choices=InventoryStatus.choices, default=InventoryStatus.AVAILABLE)

    hold_expires_at = models.DateTimeField(null=True, blank=True)
    current_hold_id = models.UUIDField(null=True, blank=True)
    current_booking_id = models.UUIDField(null=True, blank=True)

    price = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10, default="VND")

    version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = "trip_seat_inventories"
        constraints = [
            models.UniqueConstraint(fields=["trip", "seat"], name="uniq_trip_seat_inventory"),
        ]
        indexes = [
            models.Index(fields=["trip", "status"], name="idx_inventory_trip_status"),
            models.Index(fields=["trip", "hold_expires_at"], name="idx_inventory_trip_hold_exp"),
        ]
