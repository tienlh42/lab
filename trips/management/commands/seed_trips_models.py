from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from catalog.models import Carrier, Place, Vehicle
from core.enums import InventoryStatus, SeatClass, TransportType, TripStatus
from trips.models import Seat, Trip, TripSeatInventory


class Command(BaseCommand):
    help = "Seed trips models (Seat, Trip, TripSeatInventory)."

    def handle(self, *args, **options):
        required_carriers = ["VNR", "VNA"]
        required_places = ["SGN", "HAN", "DAD", "SGA"]
        required_vehicles = ["SE1", "SE2", "VN-A321-01", "VN-A321-02"]

        missing_carriers = [code for code in required_carriers if not Carrier.objects.filter(code=code).exists()]
        missing_places = [code for code in required_places if not Place.objects.filter(code=code).exists()]
        missing_vehicles = [code for code in required_vehicles if not Vehicle.objects.filter(code=code).exists()]

        if missing_carriers or missing_places or missing_vehicles:
            raise CommandError(
                "Missing catalog seed data. Run `python manage.py seed_catalog_models` first. "
                f"missing_carriers={missing_carriers}, missing_places={missing_places}, missing_vehicles={missing_vehicles}"
            )

        inserted = 0
        now = timezone.now()

        vehicles = {code: Vehicle.objects.get(code=code) for code in required_vehicles}
        carriers = {code: Carrier.objects.get(code=code) for code in required_carriers}
        places = {code: Place.objects.get(code=code) for code in required_places}

        seats_data = [
            {"vehicle": vehicles["SE1"], "seat_number": "A01", "coach": "C1", "seat_class": SeatClass.SOFT_SLEEPER},
            {"vehicle": vehicles["SE2"], "seat_number": "A02", "coach": "C1", "seat_class": SeatClass.SEAT},
            {"vehicle": vehicles["VN-A321-01"], "seat_number": "12A", "coach": None, "seat_class": SeatClass.ECONOMY},
            {"vehicle": vehicles["VN-A321-02"], "seat_number": "2A", "coach": None, "seat_class": SeatClass.BUSINESS},
        ]

        seats = []
        for item in seats_data:
            seat, created = Seat.objects.update_or_create(
                vehicle=item["vehicle"],
                coach=item["coach"],
                seat_number=item["seat_number"],
                defaults={"seat_class": item["seat_class"], "is_active": True},
            )
            seats.append(seat)
            inserted += int(created)

        trips_data = [
            {
                "trip_code": "VNA-SGN-HAN-001",
                "transport_type": TransportType.FLIGHT,
                "carrier": carriers["VNA"],
                "vehicle": vehicles["VN-A321-01"],
                "origin": places["SGN"],
                "destination": places["HAN"],
                "departure_time": now + timedelta(days=1),
                "arrival_time": now + timedelta(days=1, hours=2),
                "status": TripStatus.OPEN,
                "currency": "VND",
                "base_price": Decimal("1200000.00"),
            },
            {
                "trip_code": "VNA-HAN-DAD-001",
                "transport_type": TransportType.FLIGHT,
                "carrier": carriers["VNA"],
                "vehicle": vehicles["VN-A321-02"],
                "origin": places["HAN"],
                "destination": places["DAD"],
                "departure_time": now + timedelta(days=2),
                "arrival_time": now + timedelta(days=2, hours=1, minutes=20),
                "status": TripStatus.OPEN,
                "currency": "VND",
                "base_price": Decimal("900000.00"),
            },
            {
                "trip_code": "VNR-SGA-HAN-001",
                "transport_type": TransportType.TRAIN,
                "carrier": carriers["VNR"],
                "vehicle": vehicles["SE1"],
                "origin": places["SGA"],
                "destination": places["HAN"],
                "departure_time": now + timedelta(days=3),
                "arrival_time": now + timedelta(days=4),
                "status": TripStatus.OPEN,
                "currency": "VND",
                "base_price": Decimal("1500000.00"),
            },
            {
                "trip_code": "VNR-HAN-SGA-001",
                "transport_type": TransportType.TRAIN,
                "carrier": carriers["VNR"],
                "vehicle": vehicles["SE2"],
                "origin": places["HAN"],
                "destination": places["SGA"],
                "departure_time": now + timedelta(days=5),
                "arrival_time": now + timedelta(days=6),
                "status": TripStatus.OPEN,
                "currency": "VND",
                "base_price": Decimal("1450000.00"),
            },
        ]

        trips = []
        for item in trips_data:
            trip_code = item.pop("trip_code")
            trip, created = Trip.objects.update_or_create(trip_code=trip_code, defaults=item)
            trips.append(trip)
            inserted += int(created)

        inventory_pairs = [
            (trips[0], seats[2], Decimal("1250000.00")),
            (trips[1], seats[3], Decimal("980000.00")),
            (trips[2], seats[0], Decimal("1600000.00")),
            (trips[3], seats[1], Decimal("1500000.00")),
        ]
        for trip, seat, price in inventory_pairs:
            _, created = TripSeatInventory.objects.update_or_create(
                trip=trip,
                seat=seat,
                defaults={
                    "status": InventoryStatus.AVAILABLE,
                    "price": price,
                    "currency": "VND",
                    "hold_expires_at": None,
                    "current_hold_id": None,
                    "current_booking_id": None,
                },
            )
            inserted += int(created)

        self.stdout.write(self.style.SUCCESS(f"Trips seeding done. Newly inserted rows: {inserted}."))
        self.stdout.write(
            "Counts => seats=%s, trips=%s, inventories=%s"
            % (
                Seat.objects.count(),
                Trip.objects.count(),
                TripSeatInventory.objects.count(),
            )
        )
