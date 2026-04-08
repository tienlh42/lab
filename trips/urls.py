from django.urls import path

from .views import (
    SeatDetailAPIView,
    SeatListCreateAPIView,
    TripDetailAPIView,
    TripListCreateAPIView,
    TripSeatInventoryDetailAPIView,
    TripSeatInventoryListCreateAPIView,
)

urlpatterns = [
    path("trips/", TripListCreateAPIView.as_view(), name="trip-list-create"),
    path("trips/<uuid:trip_id>/", TripDetailAPIView.as_view(), name="trip-detail"),
    path("seats/", SeatListCreateAPIView.as_view(), name="seat-list-create"),
    path("seats/<uuid:seat_id>/", SeatDetailAPIView.as_view(), name="seat-detail"),
    path("inventories/", TripSeatInventoryListCreateAPIView.as_view(), name="inventory-list-create"),
    path("inventories/<uuid:inventory_id>/", TripSeatInventoryDetailAPIView.as_view(), name="inventory-detail"),
]
