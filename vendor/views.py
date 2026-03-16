from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from common.swagger import NOT_FOUND_RESPONSE, VALIDATION_ERROR_RESPONSE
from common.utils import get_object_or_raise, parse_bool_query_param
from vendor.models import Vendor
from vendor.serializers import VendorSerializer


class VendorListCreateAPIView(APIView):
	@swagger_auto_schema(
		operation_summary='List vendors',
		manual_parameters=[
			openapi.Parameter(
				'include_inactive',
				openapi.IN_QUERY,
				description='Set true to include soft-deleted records',
				type=openapi.TYPE_BOOLEAN,
			)
		],
		responses={200: VendorSerializer(many=True)},
	)
	def get(self, request):
		include_inactive = parse_bool_query_param(request.query_params.get('include_inactive'), default=False)
		queryset = Vendor.objects.all() if include_inactive else Vendor.objects.filter(is_active=True)
		serializer = VendorSerializer(queryset, many=True)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Create vendor',
		request_body=VendorSerializer,
		responses={201: VendorSerializer(), 400: VALIDATION_ERROR_RESPONSE},
	)
	def post(self, request):
		try:
			serializer = VendorSerializer(data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_201_CREATED)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)


class VendorDetailAPIView(APIView):
	@swagger_auto_schema(operation_summary='Retrieve vendor', responses={200: VendorSerializer(), 404: NOT_FOUND_RESPONSE})
	def get(self, request, pk):
		try:
			vendor = get_object_or_raise(Vendor, pk, active_only=True)
		except Vendor.DoesNotExist:
			return Response({'detail': 'Vendor not found.'}, status=status.HTTP_404_NOT_FOUND)
		serializer = VendorSerializer(vendor)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Update vendor',
		request_body=VendorSerializer,
		responses={200: VendorSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def put(self, request, pk):
		try:
			vendor = get_object_or_raise(Vendor, pk, active_only=True)
			serializer = VendorSerializer(vendor, data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except Vendor.DoesNotExist:
			return Response({'detail': 'Vendor not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(
		operation_summary='Partial update vendor',
		request_body=VendorSerializer,
		responses={200: VendorSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def patch(self, request, pk):
		try:
			vendor = get_object_or_raise(Vendor, pk, active_only=True)
			serializer = VendorSerializer(vendor, data=request.data, partial=True)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except Vendor.DoesNotExist:
			return Response({'detail': 'Vendor not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(operation_summary='Soft delete vendor', responses={204: 'No Content', 404: NOT_FOUND_RESPONSE})
	def delete(self, request, pk):
		try:
			vendor = get_object_or_raise(Vendor, pk, active_only=True)
		except Vendor.DoesNotExist:
			return Response({'detail': 'Vendor not found.'}, status=status.HTTP_404_NOT_FOUND)
		vendor.is_active = False
		vendor.save(update_fields=['is_active', 'updated_at'])
		return Response(status=status.HTTP_204_NO_CONTENT)
