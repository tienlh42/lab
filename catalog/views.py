from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404
from rest_framework import status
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
