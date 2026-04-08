from django.db.models import Q

from .models import Carrier, Place, Vehicle


def search_carriers(filters):
    queryset = Carrier.objects.all()

    q = filters.get("q")
    if q:
        queryset = queryset.filter(Q(code__icontains=q) | Q(name__icontains=q))

    transport_type = filters.get("transport_type")
    if transport_type:
        queryset = queryset.filter(transport_type=transport_type)

    if "is_active" in filters:
        queryset = queryset.filter(is_active=filters["is_active"])

    ordering = filters.get("ordering", "name")
    return queryset.order_by(ordering)


def search_places(filters):
    queryset = Place.objects.all()

    q = filters.get("q")
    if q:
        queryset = queryset.filter(
            Q(code__icontains=q)
            | Q(name__icontains=q)
            | Q(city__icontains=q)
            | Q(country__icontains=q)
        )

    city = filters.get("city")
    if city:
        queryset = queryset.filter(city__icontains=city)

    country = filters.get("country")
    if country:
        queryset = queryset.filter(country__icontains=country)

    ordering = filters.get("ordering", "name")
    return queryset.order_by(ordering)


def search_vehicles(filters):
    queryset = Vehicle.objects.select_related("carrier").all()

    q = filters.get("q")
    if q:
        queryset = queryset.filter(Q(code__icontains=q) | Q(name__icontains=q))

    carrier_id = filters.get("carrier_id")
    if carrier_id:
        queryset = queryset.filter(carrier_id=carrier_id)

    carrier_code = filters.get("carrier_code")
    if carrier_code:
        queryset = queryset.filter(carrier__code__iexact=carrier_code)

    transport_type = filters.get("transport_type")
    if transport_type:
        queryset = queryset.filter(transport_type=transport_type)

    ordering = filters.get("ordering", "code")
    return queryset.order_by(ordering)
