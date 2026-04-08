from rest_framework import serializers

from core.enums import TransportType

from .models import Carrier, Place, Vehicle


class CarrierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Carrier
        fields = ("id", "code", "name", "transport_type", "is_active", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class PlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = ("id", "code", "name", "city", "country", "created_at", "updated_at")
        read_only_fields = ("id", "created_at", "updated_at")


class VehicleSerializer(serializers.ModelSerializer):
    carrier_id = serializers.UUIDField(write_only=True)
    carrier = CarrierSerializer(read_only=True)

    class Meta:
        model = Vehicle
        fields = (
            "id",
            "carrier",
            "carrier_id",
            "code",
            "name",
            "transport_type",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at", "carrier")

    def validate_carrier_id(self, value):
        try:
            carrier = Carrier.objects.get(id=value)
        except Carrier.DoesNotExist as exc:
            raise serializers.ValidationError("Carrier does not exist.") from exc
        self.context["carrier_obj"] = carrier
        return value

    def validate(self, attrs):
        carrier = self.context.get("carrier_obj")
        if not carrier and self.instance:
            carrier = self.instance.carrier

        transport_type = attrs.get("transport_type", self.instance.transport_type if self.instance else None)
        if carrier and transport_type and carrier.transport_type != transport_type:
            raise serializers.ValidationError(
                {"transport_type": "Vehicle transport_type must match carrier transport_type."}
            )
        return attrs

    def create(self, validated_data):
        carrier_id = validated_data.pop("carrier_id")
        carrier = Carrier.objects.get(id=carrier_id)
        return Vehicle.objects.create(carrier=carrier, **validated_data)

    def update(self, instance, validated_data):
        carrier_id = validated_data.pop("carrier_id", None)
        if carrier_id:
            instance.carrier = Carrier.objects.get(id=carrier_id)
        return super().update(instance, validated_data)


class CarrierSearchSerializer(serializers.Serializer):
    q = serializers.CharField(required=False)
    transport_type = serializers.ChoiceField(choices=TransportType.choices, required=False)
    is_active = serializers.BooleanField(required=False)
    ordering = serializers.ChoiceField(
        choices=("name", "-name", "created_at", "-created_at", "code", "-code"),
        required=False,
        default="name",
    )


class PlaceSearchSerializer(serializers.Serializer):
    q = serializers.CharField(required=False)
    city = serializers.CharField(required=False)
    country = serializers.CharField(required=False)
    ordering = serializers.ChoiceField(
        choices=("name", "-name", "created_at", "-created_at", "code", "-code"),
        required=False,
        default="name",
    )


class VehicleSearchSerializer(serializers.Serializer):
    q = serializers.CharField(required=False)
    carrier_id = serializers.UUIDField(required=False)
    carrier_code = serializers.CharField(required=False)
    transport_type = serializers.ChoiceField(choices=TransportType.choices, required=False)
    ordering = serializers.ChoiceField(
        choices=("code", "-code", "name", "-name", "created_at", "-created_at"),
        required=False,
        default="code",
    )
