from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import (
    OpenApiExample,
    OpenApiResponse,
    extend_schema,
    extend_schema_view,
    inline_serializer,
)
from rest_framework import serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.pagination import StandardResultsSetPagination

from .models import Carrier, Place, Vehicle
from .serializers import (
    CarrierSearchSerializer,
    CarrierSerializer,
    PlaceSearchSerializer,
    PlaceSerializer,
    VehicleSearchSerializer,
    VehicleSerializer,
)
from .services import search_carriers, search_places, search_vehicles


ErrorDetailSerializer = inline_serializer(
    name="ErrorDetail",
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


CarrierListResponseSerializer = paginated_response("CarrierListResponse", CarrierSerializer)
PlaceListResponseSerializer = paginated_response("PlaceListResponse", PlaceSerializer)
VehicleListResponseSerializer = paginated_response("VehicleListResponse", VehicleSerializer)


@extend_schema_view(
    get=extend_schema(
        tags=["Catalog"],
        summary="List carriers",
        description="Advanced search carriers with pagination.",
        parameters=[CarrierSearchSerializer],
        responses={200: CarrierListResponseSerializer},
    ),
    post=extend_schema(
        tags=["Catalog"],
        summary="Create carrier",
        request=CarrierSerializer,
        responses={201: CarrierSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer)},
        examples=[
            OpenApiExample(
                "CreateCarrierRequest",
                value={"code": "VNA", "name": "Vietnam Airlines", "transport_type": "flight", "is_active": True},
                request_only=True,
            )
        ],
    ),
)
class CarrierListCreateAPIView(APIView):
    def get(self, request):
        query_serializer = CarrierSearchSerializer(data=request.query_params)
        query_serializer.is_valid(raise_exception=True)
        queryset = search_carriers(query_serializer.validated_data)

        paginator = StandardResultsSetPagination()
        page = paginator.paginate_queryset(queryset, request)
        data = CarrierSerializer(page, many=True).data
        return paginator.get_paginated_response(data)

    def post(self, request):
        serializer = CarrierSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(CarrierSerializer(instance).data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    get=extend_schema(tags=["Catalog"], summary="Get carrier detail", responses={200: CarrierSerializer, 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    put=extend_schema(tags=["Catalog"], summary="Replace carrier", request=CarrierSerializer, responses={200: CarrierSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    patch=extend_schema(tags=["Catalog"], summary="Partial update carrier", request=CarrierSerializer, responses={200: CarrierSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    delete=extend_schema(tags=["Catalog"], summary="Delete carrier", responses={204: None, 404: OpenApiResponse(response=ErrorDetailSerializer), 409: OpenApiResponse(response=ErrorDetailSerializer)}),
)
class CarrierDetailAPIView(APIView):
    def get(self, request, carrier_id):
        instance = get_object_or_404(Carrier, id=carrier_id)
        return Response(CarrierSerializer(instance).data)

    def put(self, request, carrier_id):
        instance = get_object_or_404(Carrier, id=carrier_id)
        serializer = CarrierSerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(CarrierSerializer(instance).data)

    def patch(self, request, carrier_id):
        instance = get_object_or_404(Carrier, id=carrier_id)
        serializer = CarrierSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(CarrierSerializer(instance).data)

    def delete(self, request, carrier_id):
        instance = get_object_or_404(Carrier, id=carrier_id)
        try:
            instance.delete()
        except ProtectedError:
            return Response(
                {"detail": "Carrier is referenced by other records."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    get=extend_schema(
        tags=["Catalog"],
        summary="List places",
        description="Search places by code/name/city/country with pagination.",
        parameters=[PlaceSearchSerializer],
        responses={200: PlaceListResponseSerializer},
    ),
    post=extend_schema(
        tags=["Catalog"],
        summary="Create place",
        request=PlaceSerializer,
        responses={201: PlaceSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer)},
    ),
)
class PlaceListCreateAPIView(APIView):
    def get(self, request):
        query_serializer = PlaceSearchSerializer(data=request.query_params)
        query_serializer.is_valid(raise_exception=True)
        queryset = search_places(query_serializer.validated_data)

        paginator = StandardResultsSetPagination()
        page = paginator.paginate_queryset(queryset, request)
        data = PlaceSerializer(page, many=True).data
        return paginator.get_paginated_response(data)

    def post(self, request):
        serializer = PlaceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(PlaceSerializer(instance).data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    get=extend_schema(tags=["Catalog"], summary="Get place detail", responses={200: PlaceSerializer, 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    put=extend_schema(tags=["Catalog"], summary="Replace place", request=PlaceSerializer, responses={200: PlaceSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    patch=extend_schema(tags=["Catalog"], summary="Partial update place", request=PlaceSerializer, responses={200: PlaceSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    delete=extend_schema(tags=["Catalog"], summary="Delete place", responses={204: None, 404: OpenApiResponse(response=ErrorDetailSerializer), 409: OpenApiResponse(response=ErrorDetailSerializer)}),
)
class PlaceDetailAPIView(APIView):
    def get(self, request, place_id):
        instance = get_object_or_404(Place, id=place_id)
        return Response(PlaceSerializer(instance).data)

    def put(self, request, place_id):
        instance = get_object_or_404(Place, id=place_id)
        serializer = PlaceSerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(PlaceSerializer(instance).data)

    def patch(self, request, place_id):
        instance = get_object_or_404(Place, id=place_id)
        serializer = PlaceSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(PlaceSerializer(instance).data)

    def delete(self, request, place_id):
        instance = get_object_or_404(Place, id=place_id)
        try:
            instance.delete()
        except ProtectedError:
            return Response(
                {"detail": "Place is referenced by other records."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    get=extend_schema(
        tags=["Catalog"],
        summary="List vehicles",
        description="Search vehicles by carrier, type, code/name with pagination.",
        parameters=[VehicleSearchSerializer],
        responses={200: VehicleListResponseSerializer},
    ),
    post=extend_schema(
        tags=["Catalog"],
        summary="Create vehicle",
        request=VehicleSerializer,
        responses={201: VehicleSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer)},
    ),
)
class VehicleListCreateAPIView(APIView):
    def get(self, request):
        query_serializer = VehicleSearchSerializer(data=request.query_params)
        query_serializer.is_valid(raise_exception=True)
        queryset = search_vehicles(query_serializer.validated_data)

        paginator = StandardResultsSetPagination()
        page = paginator.paginate_queryset(queryset, request)
        data = VehicleSerializer(page, many=True).data
        return paginator.get_paginated_response(data)

    def post(self, request):
        serializer = VehicleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(VehicleSerializer(instance).data, status=status.HTTP_201_CREATED)


@extend_schema_view(
    get=extend_schema(tags=["Catalog"], summary="Get vehicle detail", responses={200: VehicleSerializer, 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    put=extend_schema(tags=["Catalog"], summary="Replace vehicle", request=VehicleSerializer, responses={200: VehicleSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    patch=extend_schema(tags=["Catalog"], summary="Partial update vehicle", request=VehicleSerializer, responses={200: VehicleSerializer, 400: OpenApiResponse(response=ErrorDetailSerializer), 404: OpenApiResponse(response=ErrorDetailSerializer)}),
    delete=extend_schema(tags=["Catalog"], summary="Delete vehicle", responses={204: None, 404: OpenApiResponse(response=ErrorDetailSerializer), 409: OpenApiResponse(response=ErrorDetailSerializer)}),
)
class VehicleDetailAPIView(APIView):
    def get(self, request, vehicle_id):
        instance = get_object_or_404(Vehicle.objects.select_related("carrier"), id=vehicle_id)
        return Response(VehicleSerializer(instance).data)

    def put(self, request, vehicle_id):
        instance = get_object_or_404(Vehicle.objects.select_related("carrier"), id=vehicle_id)
        serializer = VehicleSerializer(instance, data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(VehicleSerializer(instance).data)

    def patch(self, request, vehicle_id):
        instance = get_object_or_404(Vehicle.objects.select_related("carrier"), id=vehicle_id)
        serializer = VehicleSerializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(VehicleSerializer(instance).data)

    def delete(self, request, vehicle_id):
        instance = get_object_or_404(Vehicle, id=vehicle_id)
        try:
            instance.delete()
        except ProtectedError:
            return Response(
                {"detail": "Vehicle is referenced by other records."},
                status=status.HTTP_409_CONFLICT,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)
