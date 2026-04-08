from django.urls import path

from .views import (
    CarrierDetailAPIView,
    CarrierListCreateAPIView,
    PlaceDetailAPIView,
    PlaceListCreateAPIView,
    VehicleDetailAPIView,
    VehicleListCreateAPIView,
)

urlpatterns = [
    path("carriers/", CarrierListCreateAPIView.as_view(), name="carrier-list-create"),
    path("carriers/<uuid:carrier_id>/", CarrierDetailAPIView.as_view(), name="carrier-detail"),
    path("places/", PlaceListCreateAPIView.as_view(), name="place-list-create"),
    path("places/<uuid:place_id>/", PlaceDetailAPIView.as_view(), name="place-detail"),
    path("vehicles/", VehicleListCreateAPIView.as_view(), name="vehicle-list-create"),
    path("vehicles/<uuid:vehicle_id>/", VehicleDetailAPIView.as_view(), name="vehicle-detail"),
]
