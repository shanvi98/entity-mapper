from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from common.swagger import NOT_FOUND_RESPONSE, VALIDATION_ERROR_RESPONSE
from common.utils import get_object_or_raise, parse_bool_query_param
from product.models import Product
from product.serializers import ProductSerializer


class ProductListCreateAPIView(APIView):
	@swagger_auto_schema(
		operation_summary='List products',
		manual_parameters=[
			openapi.Parameter('vendor_id', openapi.IN_QUERY, description='Filter products by vendor id', type=openapi.TYPE_INTEGER),
			openapi.Parameter('include_inactive', openapi.IN_QUERY, description='Set true to include soft-deleted records', type=openapi.TYPE_BOOLEAN),
		],
		responses={200: ProductSerializer(many=True)},
	)
	def get(self, request):
		include_inactive = parse_bool_query_param(request.query_params.get('include_inactive'), default=False)
		queryset = Product.objects.all() if include_inactive else Product.objects.filter(is_active=True)

		vendor_id = request.query_params.get('vendor_id')
		if vendor_id:
			queryset = queryset.filter(vendor_mappings__vendor_id=vendor_id, vendor_mappings__is_active=True).distinct()

		serializer = ProductSerializer(queryset, many=True)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Create product',
		request_body=ProductSerializer,
		responses={201: ProductSerializer(), 400: VALIDATION_ERROR_RESPONSE},
	)
	def post(self, request):
		try:
			serializer = ProductSerializer(data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_201_CREATED)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)


class ProductDetailAPIView(APIView):
	@swagger_auto_schema(operation_summary='Retrieve product', responses={200: ProductSerializer(), 404: NOT_FOUND_RESPONSE})
	def get(self, request, pk):
		try:
			product = get_object_or_raise(Product, pk, active_only=True)
		except Product.DoesNotExist:
			return Response({'detail': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)
		serializer = ProductSerializer(product)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Update product',
		request_body=ProductSerializer,
		responses={200: ProductSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def put(self, request, pk):
		try:
			product = get_object_or_raise(Product, pk, active_only=True)
			serializer = ProductSerializer(product, data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except Product.DoesNotExist:
			return Response({'detail': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(
		operation_summary='Partial update product',
		request_body=ProductSerializer,
		responses={200: ProductSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def patch(self, request, pk):
		try:
			product = get_object_or_raise(Product, pk, active_only=True)
			serializer = ProductSerializer(product, data=request.data, partial=True)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except Product.DoesNotExist:
			return Response({'detail': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(operation_summary='Soft delete product', responses={204: 'No Content', 404: NOT_FOUND_RESPONSE})
	def delete(self, request, pk):
		try:
			product = get_object_or_raise(Product, pk, active_only=True)
		except Product.DoesNotExist:
			return Response({'detail': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)
		product.is_active = False
		product.save(update_fields=['is_active', 'updated_at'])
		return Response(status=status.HTTP_204_NO_CONTENT)
