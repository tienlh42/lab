from django.utils import timezone
from rest_framework import serializers

from catalog.models import Carrier, Place, Vehicle
from core.enums import InventoryStatus, SeatClass, TransportType, TripStatus

from .models import Seat, Trip, TripSeatInventory


class TripSerializer(serializers.ModelSerializer):
    carrier_id = serializers.UUIDField(write_only=True)
    vehicle_id = serializers.UUIDField(write_only=True)
    origin_id = serializers.UUIDField(write_only=True)
    destination_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = Trip
        fields = (
            "id",
            "trip_code",
            "transport_type",
            "carrier",
            "carrier_id",
            "vehicle",
            "vehicle_id",
            "origin",
            "origin_id",
            "destination",
            "destination_id",
            "departure_time",
            "arrival_time",
            "status",
            "currency",
            "base_price",
            "version",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "carrier",
            "vehicle",
            "origin",
            "destination",
            "version",
            "created_at",
            "updated_at",
        )

    def _get_obj(self, model_cls, field_name, value):
        try:
            return model_cls.objects.get(id=value)
        except model_cls.DoesNotExist as exc:
            raise serializers.ValidationError({field_name: "Invalid reference."}) from exc

    def validate_base_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("base_price must be greater than 0.")
        return value

    def validate(self, attrs):
        instance = self.instance

        carrier_id = attrs.get("carrier_id")
        vehicle_id = attrs.get("vehicle_id")
        origin_id = attrs.get("origin_id")
        destination_id = attrs.get("destination_id")

        carrier = self._get_obj(Carrier, "carrier_id", carrier_id) if carrier_id else (instance.carrier if instance else None)
        vehicle = self._get_obj(Vehicle, "vehicle_id", vehicle_id) if vehicle_id else (instance.vehicle if instance else None)
        origin = self._get_obj(Place, "origin_id", origin_id) if origin_id else (instance.origin if instance else None)
        destination = (
            self._get_obj(Place, "destination_id", destination_id)
            if destination_id
            else (instance.destination if instance else None)
        )

        transport_type = attrs.get("transport_type", instance.transport_type if instance else None)
        departure_time = attrs.get("departure_time", instance.departure_time if instance else None)
        arrival_time = attrs.get("arrival_time", instance.arrival_time if instance else None)

        if origin and destination and origin.id == destination.id:
            raise serializers.ValidationError({"destination_id": "destination must be different from origin."})

        if departure_time and arrival_time and arrival_time <= departure_time:
            raise serializers.ValidationError({"arrival_time": "arrival_time must be after departure_time."})

        if carrier and vehicle and vehicle.carrier_id != carrier.id:
            raise serializers.ValidationError({"vehicle_id": "Vehicle does not belong to selected carrier."})

        if transport_type:
            if carrier and carrier.transport_type != transport_type:
                raise serializers.ValidationError({"transport_type": "transport_type must match carrier."})
            if vehicle and vehicle.transport_type != transport_type:
                raise serializers.ValidationError({"transport_type": "transport_type must match vehicle."})

        return attrs

    def create(self, validated_data):
        carrier = Carrier.objects.get(id=validated_data.pop("carrier_id"))
        vehicle = Vehicle.objects.get(id=validated_data.pop("vehicle_id"))
        origin = Place.objects.get(id=validated_data.pop("origin_id"))
        destination = Place.objects.get(id=validated_data.pop("destination_id"))
        return Trip.objects.create(
            carrier=carrier,
            vehicle=vehicle,
            origin=origin,
            destination=destination,
            **validated_data,
        )

    def update(self, instance, validated_data):
        if "carrier_id" in validated_data:
            instance.carrier = Carrier.objects.get(id=validated_data.pop("carrier_id"))
        if "vehicle_id" in validated_data:
            instance.vehicle = Vehicle.objects.get(id=validated_data.pop("vehicle_id"))
        if "origin_id" in validated_data:
            instance.origin = Place.objects.get(id=validated_data.pop("origin_id"))
        if "destination_id" in validated_data:
            instance.destination = Place.objects.get(id=validated_data.pop("destination_id"))
        instance.version += 1
        return super().update(instance, validated_data)


class SeatSerializer(serializers.ModelSerializer):
    vehicle_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = Seat
        fields = (
            "id",
            "vehicle",
            "vehicle_id",
            "seat_number",
            "coach",
            "seat_class",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "vehicle", "created_at", "updated_at")

    def validate_vehicle_id(self, value):
        try:
            Vehicle.objects.get(id=value)
        except Vehicle.DoesNotExist as exc:
            raise serializers.ValidationError("Vehicle does not exist.") from exc
        return value

    def create(self, validated_data):
        vehicle = Vehicle.objects.get(id=validated_data.pop("vehicle_id"))
        return Seat.objects.create(vehicle=vehicle, **validated_data)

    def update(self, instance, validated_data):
        if "vehicle_id" in validated_data:
            instance.vehicle = Vehicle.objects.get(id=validated_data.pop("vehicle_id"))
        return super().update(instance, validated_data)


class TripSeatInventorySerializer(serializers.ModelSerializer):
    trip_id = serializers.UUIDField(write_only=True)
    seat_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = TripSeatInventory
        fields = (
            "id",
            "trip",
            "trip_id",
            "seat",
            "seat_id",
            "status",
            "hold_expires_at",
            "current_hold_id",
            "current_booking_id",
            "price",
            "currency",
            "version",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "trip", "seat", "version", "created_at", "updated_at")

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("price must be greater than 0.")
        return value

    def validate(self, attrs):
        instance = self.instance

        trip = Trip.objects.filter(id=attrs.get("trip_id")).first() if attrs.get("trip_id") else (instance.trip if instance else None)
        seat = Seat.objects.filter(id=attrs.get("seat_id")).first() if attrs.get("seat_id") else (instance.seat if instance else None)
        status_value = attrs.get("status", instance.status if instance else InventoryStatus.AVAILABLE)

        if attrs.get("trip_id") and not trip:
            raise serializers.ValidationError({"trip_id": "Trip does not exist."})

        if attrs.get("seat_id") and not seat:
            raise serializers.ValidationError({"seat_id": "Seat does not exist."})

        if trip and seat and seat.vehicle_id != trip.vehicle_id:
            raise serializers.ValidationError({"seat_id": "Seat must belong to the trip vehicle."})

        if status_value == InventoryStatus.AVAILABLE:
            if attrs.get("current_hold_id") or attrs.get("current_booking_id"):
                raise serializers.ValidationError(
                    "AVAILABLE inventory cannot have current_hold_id or current_booking_id."
                )
        elif status_value == InventoryStatus.HELD:
            hold_expires_at = attrs.get(
                "hold_expires_at",
                instance.hold_expires_at if instance else None,
            )
            current_hold_id = attrs.get(
                "current_hold_id",
                instance.current_hold_id if instance else None,
            )
            if not hold_expires_at or not current_hold_id:
                raise serializers.ValidationError(
                    "HELD inventory requires hold_expires_at and current_hold_id."
                )
            if hold_expires_at <= timezone.now():
                raise serializers.ValidationError({"hold_expires_at": "hold_expires_at must be in the future."})
        elif status_value == InventoryStatus.BOOKED:
            current_booking_id = attrs.get(
                "current_booking_id",
                instance.current_booking_id if instance else None,
            )
            if not current_booking_id:
                raise serializers.ValidationError("BOOKED inventory requires current_booking_id.")

        return attrs

    def create(self, validated_data):
        trip = Trip.objects.get(id=validated_data.pop("trip_id"))
        seat = Seat.objects.get(id=validated_data.pop("seat_id"))
        return TripSeatInventory.objects.create(trip=trip, seat=seat, **validated_data)

    def update(self, instance, validated_data):
        if "trip_id" in validated_data:
            instance.trip = Trip.objects.get(id=validated_data.pop("trip_id"))
        if "seat_id" in validated_data:
            instance.seat = Seat.objects.get(id=validated_data.pop("seat_id"))
        instance.version += 1
        return super().update(instance, validated_data)


class TripSearchSerializer(serializers.Serializer):
    q = serializers.CharField(required=False)
    carrier_id = serializers.UUIDField(required=False)
    vehicle_id = serializers.UUIDField(required=False)
    origin_id = serializers.UUIDField(required=False)
    destination_id = serializers.UUIDField(required=False)
    status = serializers.ChoiceField(choices=TripStatus.choices, required=False)
    transport_type = serializers.ChoiceField(choices=TransportType.choices, required=False)
    departure_from = serializers.DateTimeField(required=False)
    departure_to = serializers.DateTimeField(required=False)
    arrival_from = serializers.DateTimeField(required=False)
    arrival_to = serializers.DateTimeField(required=False)
    min_price = serializers.DecimalField(max_digits=12, decimal_places=2, required=False)
    max_price = serializers.DecimalField(max_digits=12, decimal_places=2, required=False)
    ordering = serializers.ChoiceField(
        choices=("departure_time", "-departure_time", "base_price", "-base_price", "created_at", "-created_at"),
        required=False,
        default="departure_time",
    )

    def validate(self, attrs):
        if attrs.get("departure_from") and attrs.get("departure_to"):
            if attrs["departure_from"] > attrs["departure_to"]:
                raise serializers.ValidationError("departure_from must be <= departure_to.")
        if attrs.get("arrival_from") and attrs.get("arrival_to"):
            if attrs["arrival_from"] > attrs["arrival_to"]:
                raise serializers.ValidationError("arrival_from must be <= arrival_to.")
        if attrs.get("min_price") is not None and attrs.get("max_price") is not None:
            if attrs["min_price"] > attrs["max_price"]:
                raise serializers.ValidationError("min_price must be <= max_price.")
        return attrs


class SeatSearchSerializer(serializers.Serializer):
    q = serializers.CharField(required=False)
    vehicle_id = serializers.UUIDField(required=False)
    seat_class = serializers.ChoiceField(choices=SeatClass.choices, required=False)
    coach = serializers.CharField(required=False)
    is_active = serializers.BooleanField(required=False)
    ordering = serializers.ChoiceField(
        choices=("seat_number", "-seat_number", "created_at", "-created_at"),
        required=False,
        default="seat_number",
    )


class InventorySearchSerializer(serializers.Serializer):
    trip_id = serializers.UUIDField(required=False)
    vehicle_id = serializers.UUIDField(required=False)
    seat_class = serializers.ChoiceField(choices=SeatClass.choices, required=False)
    status = serializers.ChoiceField(choices=InventoryStatus.choices, required=False)
    q = serializers.CharField(required=False)
    price_min = serializers.DecimalField(max_digits=12, decimal_places=2, required=False)
    price_max = serializers.DecimalField(max_digits=12, decimal_places=2, required=False)
    hold_expired = serializers.BooleanField(required=False)
    ordering = serializers.ChoiceField(
        choices=("price", "-price", "created_at", "-created_at", "hold_expires_at", "-hold_expires_at"),
        required=False,
        default="price",
    )

    def validate(self, attrs):
        if attrs.get("price_min") is not None and attrs.get("price_max") is not None:
            if attrs["price_min"] > attrs["price_max"]:
                raise serializers.ValidationError("price_min must be <= price_max.")
        return attrs
