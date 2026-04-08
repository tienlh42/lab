from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view, inline_serializer
from rest_framework import serializers, status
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


ErrorDetailSerializer = inline_serializer(
    name="TripsErrorDetail",
    fields={"detail": serializers.CharField()},
)


def paginated_response(name, item_serializer):
    return inline_serializer(
        name=name,
        fields={
            "count": serializers.IntegerField(),
            "next": serializers.CharField(allow_null=True),
            "previous": serializers.CharField(allow_null=True),
            "results": item_serializer(many=True),
        },
    )


TripListResponseSerializer = paginated_response("TripListResponse", TripSerializer)
SeatListResponseSerializer = paginated_response("SeatListResponse", SeatSerializer)
InventoryListResponseSerializer = paginated_response("InventoryListResponse", TripSeatInventorySerializer)


@extend_schema_view(
    get=extend_schema(
        tags=["Trips"],
        summary="List trips",
        description="Advanced search trips by route, time window, status, transport type and price range.",
        parameters=[TripSearchSerializer],
        responses={200: TripListResponseSerializer},
    ),
    post=extend_schema(
        tags=["Trips"],
        summary="Create trip",
        request=TripSerializer,
        responses={201: TripSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer)},
    ),
)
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


@extend_schema_view(
    get=extend_schema(tags=["Trips"], summary="Get trip detail", responses={200: TripSerializer, 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    put=extend_schema(tags=["Trips"], summary="Replace trip", request=TripSerializer, responses={200: TripSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    patch=extend_schema(tags=["Trips"], summary="Partial update trip", request=TripSerializer, responses={200: TripSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    delete=extend_schema(tags=["Trips"], summary="Delete trip", responses={204: None, 404: OpenApiResponse(response=ErrorDetailSerializer), 409: OpenApiResponse(response=ErrorDetailSerializer)}),
)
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


@extend_schema_view(
    get=extend_schema(
        tags=["Trips"],
        summary="List seats",
        description="Search seats by vehicle, class, coach and active status.",
        parameters=[SeatSearchSerializer],
        responses={200: SeatListResponseSerializer},
    ),
    post=extend_schema(
        tags=["Trips"],
        summary="Create seat",
        request=SeatSerializer,
        responses={201: SeatSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer)},
    ),
)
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


@extend_schema_view(
    get=extend_schema(tags=["Trips"], summary="Get seat detail", responses={200: SeatSerializer, 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    put=extend_schema(tags=["Trips"], summary="Replace seat", request=SeatSerializer, responses={200: SeatSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    patch=extend_schema(tags=["Trips"], summary="Partial update seat", request=SeatSerializer, responses={200: SeatSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    delete=extend_schema(tags=["Trips"], summary="Delete seat", responses={204: None, 404: OpenApiResponse(response=ErrorDetailSerializer), 409: OpenApiResponse(response=ErrorDetailSerializer)}),
)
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


@extend_schema_view(
    get=extend_schema(
        tags=["Trips"],
        summary="List trip seat inventories",
        description="Search inventory by trip, vehicle, seat class, status, hold expiration and price range.",
        parameters=[InventorySearchSerializer],
        responses={200: InventoryListResponseSerializer},
    ),
    post=extend_schema(
        tags=["Trips"],
        summary="Create trip seat inventory",
        request=TripSeatInventorySerializer,
        responses={201: TripSeatInventorySerializer, 400: OpenApiResponse(response=ErrorDetailSerializer)},
    ),
)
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


@extend_schema_view(
    get=extend_schema(tags=["Trips"], summary="Get trip seat inventory detail", responses={200: TripSeatInventorySerializer, 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    put=extend_schema(tags=["Trips"], summary="Replace trip seat inventory", request=TripSeatInventorySerializer, responses={200: TripSeatInventorySerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    patch=extend_schema(tags=["Trips"], summary="Partial update trip seat inventory", request=TripSeatInventorySerializer, responses={200: TripSeatInventorySerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    delete=extend_schema(tags=["Trips"], summary="Delete trip seat inventory", responses={204: None, 404: OpenApiResponse(response=ErrorDetailSerializer), 409: OpenApiResponse(response=ErrorDetailSerializer)}),
)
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
