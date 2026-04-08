from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.pagination import StandardResultsSetPagination

from .models import Seat, Trip, TripSeatInventory
from .serializers import (
    InventorySearchSerializer,
    SeatSearchSerializer,
    SeatSerializer,
    TripSearchSerializer,
    TripSeatInventorySerializer,
    TripSerializer,
)
from .services import search_seats, search_trip_inventories, search_trips


class TripListCreateAPIView(APIView):
    def get(self, request):
        query_serializer = TripSearchSerializer(data=request.query_params)
        query_serializer.is_valid(raise_exception=True)
        queryset = search_trips(query_serializer.validated_data)

        paginator = StandardResultsSetPagination()
        page = paginator.paginate_queryset(queryset, request)
        data = TripSerializer(page, many=True).data
        return paginator.get_paginated_response(data)

    def post(self, request):
        serializer = TripSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(TripSerializer(instance).data, status=status.HTTP_201_CREATED)


class TripDetailAPIView(APIView):
    def get(self, request, trip_id):
        instance = get_object_or_404(Trip.objects.select_related("carrier", "vehicle", "origin", "destination"), id=trip_id)
        return Response(TripSerializer(instance).data)

    def put(self, request, trip_id):
        instance = get_object_or_404(Trip, id=trip_id)
        serializer = TripSerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(TripSerializer(instance).data)

    def patch(self, request, trip_id):
        instance = get_object_or_404(Trip, id=trip_id)
        serializer = TripSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(TripSerializer(instance).data)

    def delete(self, request, trip_id):
        instance = get_object_or_404(Trip, id=trip_id)
        try:
            instance.delete()
        except ProtectedError:
            return Response(
                {"detail": "Trip is referenced by other records."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class SeatListCreateAPIView(APIView):
    def get(self, request):
        query_serializer = SeatSearchSerializer(data=request.query_params)
        query_serializer.is_valid(raise_exception=True)
        queryset = search_seats(query_serializer.validated_data)

        paginator = StandardResultsSetPagination()
        page = paginator.paginate_queryset(queryset, request)
        data = SeatSerializer(page, many=True).data
        return paginator.get_paginated_response(data)

    def post(self, request):
        serializer = SeatSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(SeatSerializer(instance).data, status=status.HTTP_201_CREATED)


class SeatDetailAPIView(APIView):
    def get(self, request, seat_id):
        instance = get_object_or_404(Seat.objects.select_related("vehicle"), id=seat_id)
        return Response(SeatSerializer(instance).data)

    def put(self, request, seat_id):
        instance = get_object_or_404(Seat, id=seat_id)
        serializer = SeatSerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(SeatSerializer(instance).data)

    def patch(self, request, seat_id):
        instance = get_object_or_404(Seat, id=seat_id)
        serializer = SeatSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(SeatSerializer(instance).data)

    def delete(self, request, seat_id):
        instance = get_object_or_404(Seat, id=seat_id)
        try:
            instance.delete()
        except ProtectedError:
            return Response(
                {"detail": "Seat is referenced by other records."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class TripSeatInventoryListCreateAPIView(APIView):
    def get(self, request):
        query_serializer = InventorySearchSerializer(data=request.query_params)
        query_serializer.is_valid(raise_exception=True)
        queryset = search_trip_inventories(query_serializer.validated_data)

        paginator = StandardResultsSetPagination()
        page = paginator.paginate_queryset(queryset, request)
        data = TripSeatInventorySerializer(page, many=True).data
        return paginator.get_paginated_response(data)

    def post(self, request):
        serializer = TripSeatInventorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(TripSeatInventorySerializer(instance).data, status=status.HTTP_201_CREATED)


class TripSeatInventoryDetailAPIView(APIView):
    def get(self, request, inventory_id):
        instance = get_object_or_404(
            TripSeatInventory.objects.select_related("trip", "seat"),
            id=inventory_id,
        )
        return Response(TripSeatInventorySerializer(instance).data)

    def put(self, request, inventory_id):
        instance = get_object_or_404(TripSeatInventory, id=inventory_id)
        serializer = TripSeatInventorySerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(TripSeatInventorySerializer(instance).data)

    def patch(self, request, inventory_id):
        instance = get_object_or_404(TripSeatInventory, id=inventory_id)
        serializer = TripSeatInventorySerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(TripSeatInventorySerializer(instance).data)

    def delete(self, request, inventory_id):
        instance = get_object_or_404(TripSeatInventory, id=inventory_id)
        try:
            instance.delete()
        except ProtectedError:
            return Response(
                {"detail": "Trip inventory is referenced by other records."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
