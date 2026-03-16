from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from common.swagger import NOT_FOUND_RESPONSE, VALIDATION_ERROR_RESPONSE
from common.utils import get_object_or_raise, parse_bool_query_param
from vendor_product_mapping.models import VendorProductMapping
from vendor_product_mapping.serializers import VendorProductMappingSerializer


class VendorProductMappingListCreateAPIView(APIView):
	@swagger_auto_schema(
		operation_summary='List vendor-product mappings',
		manual_parameters=[
			openapi.Parameter('vendor_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter by vendor id'),
			openapi.Parameter('product_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter by product id'),
			openapi.Parameter('include_inactive', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, description='Set true to include soft-deleted records'),
		],
		responses={200: VendorProductMappingSerializer(many=True)},
	)
	def get(self, request):
		include_inactive = parse_bool_query_param(request.query_params.get('include_inactive'), default=False)
		queryset = VendorProductMapping.objects.all() if include_inactive else VendorProductMapping.objects.filter(is_active=True)

		vendor_id = request.query_params.get('vendor_id')
		product_id = request.query_params.get('product_id')

		if vendor_id:
			queryset = queryset.filter(vendor_id=vendor_id)
		if product_id:
			queryset = queryset.filter(product_id=product_id)

		serializer = VendorProductMappingSerializer(queryset, many=True)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Create vendor-product mapping',
		request_body=VendorProductMappingSerializer,
		responses={201: VendorProductMappingSerializer(), 400: VALIDATION_ERROR_RESPONSE},
	)
	def post(self, request):
		try:
			serializer = VendorProductMappingSerializer(data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_201_CREATED)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)


class VendorProductMappingDetailAPIView(APIView):
	@swagger_auto_schema(
		operation_summary='Retrieve vendor-product mapping',
		responses={200: VendorProductMappingSerializer(), 404: NOT_FOUND_RESPONSE},
	)
	def get(self, request, pk):
		try:
			mapping = get_object_or_raise(VendorProductMapping, pk, active_only=True)
		except VendorProductMapping.DoesNotExist:
			return Response({'detail': 'VendorProductMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		serializer = VendorProductMappingSerializer(mapping)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Update vendor-product mapping',
		request_body=VendorProductMappingSerializer,
		responses={200: VendorProductMappingSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def put(self, request, pk):
		try:
			mapping = get_object_or_raise(VendorProductMapping, pk, active_only=True)
			serializer = VendorProductMappingSerializer(mapping, data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except VendorProductMapping.DoesNotExist:
			return Response({'detail': 'VendorProductMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(
		operation_summary='Partial update vendor-product mapping',
		request_body=VendorProductMappingSerializer,
		responses={200: VendorProductMappingSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def patch(self, request, pk):
		try:
			mapping = get_object_or_raise(VendorProductMapping, pk, active_only=True)
			serializer = VendorProductMappingSerializer(mapping, data=request.data, partial=True)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except VendorProductMapping.DoesNotExist:
			return Response({'detail': 'VendorProductMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(operation_summary='Soft delete vendor-product mapping', responses={204: 'No Content', 404: NOT_FOUND_RESPONSE})
	def delete(self, request, pk):
		try:
			mapping = get_object_or_raise(VendorProductMapping, pk, active_only=True)
		except VendorProductMapping.DoesNotExist:
			return Response({'detail': 'VendorProductMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		mapping.is_active = False
		mapping.save(update_fields=['is_active', 'updated_at'])
		return Response(status=status.HTTP_204_NO_CONTENT)
