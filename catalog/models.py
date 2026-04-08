from django.db import models

from core.enums import TransportType
from core.models import BaseModel


class Carrier(BaseModel):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=255)
    transport_type = models.CharField(max_length=20, choices=TransportType.choices)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "catalog_carriers"


class Place(BaseModel):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=255)
    city = models.CharField(max_length=255, blank=True, null=True)
    country = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = "catalog_places"


class Vehicle(BaseModel):
    carrier = models.ForeignKey("catalog.Carrier", on_delete=models.PROTECT, related_name="vehicles")
    code = models.CharField(max_length=50)
    name = models.CharField(max_length=255, blank=True, null=True)
    transport_type = models.CharField(max_length=20, choices=TransportType.choices)

    class Meta:
        db_table = "catalog_vehicles"
        constraints = [
            models.UniqueConstraint(fields=["carrier", "code"], name="uniq_vehicle_per_carrier"),
        ]
