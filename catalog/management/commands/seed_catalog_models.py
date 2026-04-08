from django.core.management.base import BaseCommand

from catalog.models import Carrier, Place, Vehicle
from core.enums import TransportType


class Command(BaseCommand):
    help = "Seed catalog models (Carrier, Place, Vehicle)."

    def handle(self, *args, **options):
        inserted = 0

        carriers_data = [
            {"code": "VNR", "name": "Vietnam Railways", "transport_type": TransportType.TRAIN},
            {"code": "VNA", "name": "Vietnam Airlines", "transport_type": TransportType.FLIGHT},
        ]
        places_data = [
            {"code": "SGN", "name": "Tan Son Nhat Airport", "city": "Ho Chi Minh", "country": "Vietnam"},
            {"code": "HAN", "name": "Noi Bai Airport", "city": "Ha Noi", "country": "Vietnam"},
            {"code": "DAD", "name": "Da Nang Airport", "city": "Da Nang", "country": "Vietnam"},
            {"code": "SGA", "name": "Sai Gon Station", "city": "Ho Chi Minh", "country": "Vietnam"},
        ]

        carriers = {}
        for item in carriers_data:
            _, created = Carrier.objects.update_or_create(code=item["code"], defaults=item)
            carriers[item["code"]] = Carrier.objects.get(code=item["code"])
            inserted += int(created)

        for item in places_data:
            _, created = Place.objects.update_or_create(code=item["code"], defaults=item)
            inserted += int(created)

        vehicles_data = [
            {
                "carrier": carriers["VNR"],
                "code": "SE1",
                "name": "Reunification Express SE1",
                "transport_type": TransportType.TRAIN,
            },
            {
                "carrier": carriers["VNR"],
                "code": "SE2",
                "name": "Reunification Express SE2",
                "transport_type": TransportType.TRAIN,
            },
            {
                "carrier": carriers["VNA"],
                "code": "VN-A321-01",
                "name": "Airbus A321 #01",
                "transport_type": TransportType.FLIGHT,
            },
            {
                "carrier": carriers["VNA"],
                "code": "VN-A321-02",
                "name": "Airbus A321 #02",
                "transport_type": TransportType.FLIGHT,
            },
        ]

        for item in vehicles_data:
            _, created = Vehicle.objects.update_or_create(
                carrier=item["carrier"],
                code=item["code"],
                defaults={
                    "name": item["name"],
                    "transport_type": item["transport_type"],
                },
            )
            inserted += int(created)

        self.stdout.write(self.style.SUCCESS(f"Catalog seeding done. Newly inserted rows: {inserted}."))
        self.stdout.write(
            "Counts => carriers=%s, places=%s, vehicles=%s"
            % (
                Carrier.objects.count(),
                Place.objects.count(),
                Vehicle.objects.count(),
            )
        )
