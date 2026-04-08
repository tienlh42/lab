from django.db.models import Q
from django.utils import timezone

from .models import Seat, Trip, TripSeatInventory


def search_trips(filters):
    queryset = Trip.objects.select_related("carrier", "vehicle", "origin", "destination").all()

    q = filters.get("q")
    if q:
        queryset = queryset.filter(
            Q(trip_code__icontains=q)
            | Q(carrier__code__icontains=q)
            | Q(carrier__name__icontains=q)
            | Q(origin__code__icontains=q)
            | Q(destination__code__icontains=q)
        )

    for field in ["carrier_id", "vehicle_id", "origin_id", "destination_id", "status", "transport_type"]:
        value = filters.get(field)
        if value:
            queryset = queryset.filter(**{field: value})

    if filters.get("departure_from"):
        queryset = queryset.filter(departure_time__gte=filters["departure_from"])
    if filters.get("departure_to"):
        queryset = queryset.filter(departure_time__lte=filters["departure_to"])
    if filters.get("arrival_from"):
        queryset = queryset.filter(arrival_time__gte=filters["arrival_from"])
    if filters.get("arrival_to"):
        queryset = queryset.filter(arrival_time__lte=filters["arrival_to"])
    if filters.get("min_price") is not None:
        queryset = queryset.filter(base_price__gte=filters["min_price"])
    if filters.get("max_price") is not None:
        queryset = queryset.filter(base_price__lte=filters["max_price"])

    ordering = filters.get("ordering", "departure_time")
    return queryset.order_by(ordering)


def search_seats(filters):
    queryset = Seat.objects.select_related("vehicle", "vehicle__carrier").all()

    q = filters.get("q")
    if q:
        queryset = queryset.filter(Q(seat_number__icontains=q) | Q(coach__icontains=q))

    vehicle_id = filters.get("vehicle_id")
    if vehicle_id:
        queryset = queryset.filter(vehicle_id=vehicle_id)

    seat_class = filters.get("seat_class")
    if seat_class:
        queryset = queryset.filter(seat_class=seat_class)

    coach = filters.get("coach")
    if coach:
        queryset = queryset.filter(coach__iexact=coach)

    if "is_active" in filters:
        queryset = queryset.filter(is_active=filters["is_active"])

    ordering = filters.get("ordering", "seat_number")
    return queryset.order_by(ordering)


def search_trip_inventories(filters):
    queryset = TripSeatInventory.objects.select_related(
        "trip",
        "trip__origin",
        "trip__destination",
        "seat",
        "seat__vehicle",
    ).all()

    trip_id = filters.get("trip_id")
    if trip_id:
        queryset = queryset.filter(trip_id=trip_id)

    vehicle_id = filters.get("vehicle_id")
    if vehicle_id:
        queryset = queryset.filter(seat__vehicle_id=vehicle_id)

    seat_class = filters.get("seat_class")
    if seat_class:
        queryset = queryset.filter(seat__seat_class=seat_class)

    status_value = filters.get("status")
    if status_value:
        queryset = queryset.filter(status=status_value)

    q = filters.get("q")
    if q:
        queryset = queryset.filter(Q(seat__seat_number__icontains=q) | Q(seat__coach__icontains=q))

    if filters.get("price_min") is not None:
        queryset = queryset.filter(price__gte=filters["price_min"])
    if filters.get("price_max") is not None:
        queryset = queryset.filter(price__lte=filters["price_max"])

    hold_expired = filters.get("hold_expired")
    if hold_expired is True:
        queryset = queryset.filter(hold_expires_at__isnull=False, hold_expires_at__lt=timezone.now())
    elif hold_expired is False:
        queryset = queryset.filter(Q(hold_expires_at__isnull=True) | Q(hold_expires_at__gte=timezone.now()))

    ordering = filters.get("ordering", "price")
    return queryset.order_by(ordering)
