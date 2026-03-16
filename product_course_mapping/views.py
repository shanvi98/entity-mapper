from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from common.swagger import NOT_FOUND_RESPONSE, VALIDATION_ERROR_RESPONSE
from common.utils import get_object_or_raise, parse_bool_query_param
from product_course_mapping.models import ProductCourseMapping
from product_course_mapping.serializers import ProductCourseMappingSerializer


class ProductCourseMappingListCreateAPIView(APIView):
	@swagger_auto_schema(
		operation_summary='List product-course mappings',
		manual_parameters=[
			openapi.Parameter('product_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter by product id'),
			openapi.Parameter('course_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter by course id'),
			openapi.Parameter('include_inactive', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, description='Set true to include soft-deleted records'),
		],
		responses={200: ProductCourseMappingSerializer(many=True)},
	)
	def get(self, request):
		include_inactive = parse_bool_query_param(request.query_params.get('include_inactive'), default=False)
		queryset = ProductCourseMapping.objects.all() if include_inactive else ProductCourseMapping.objects.filter(is_active=True)

		product_id = request.query_params.get('product_id')
		course_id = request.query_params.get('course_id')
		if product_id:
			queryset = queryset.filter(product_id=product_id)
		if course_id:
			queryset = queryset.filter(course_id=course_id)

		serializer = ProductCourseMappingSerializer(queryset, many=True)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Create product-course mapping',
		request_body=ProductCourseMappingSerializer,
		responses={201: ProductCourseMappingSerializer(), 400: VALIDATION_ERROR_RESPONSE},
	)
	def post(self, request):
		try:
			serializer = ProductCourseMappingSerializer(data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_201_CREATED)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)


class ProductCourseMappingDetailAPIView(APIView):
	@swagger_auto_schema(operation_summary='Retrieve product-course mapping', responses={200: ProductCourseMappingSerializer(), 404: NOT_FOUND_RESPONSE})
	def get(self, request, pk):
		try:
			mapping = get_object_or_raise(ProductCourseMapping, pk, active_only=True)
		except ProductCourseMapping.DoesNotExist:
			return Response({'detail': 'ProductCourseMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		serializer = ProductCourseMappingSerializer(mapping)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Update product-course mapping',
		request_body=ProductCourseMappingSerializer,
		responses={200: ProductCourseMappingSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def put(self, request, pk):
		try:
			mapping = get_object_or_raise(ProductCourseMapping, pk, active_only=True)
			serializer = ProductCourseMappingSerializer(mapping, data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except ProductCourseMapping.DoesNotExist:
			return Response({'detail': 'ProductCourseMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(
		operation_summary='Partial update product-course mapping',
		request_body=ProductCourseMappingSerializer,
		responses={200: ProductCourseMappingSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def patch(self, request, pk):
		try:
			mapping = get_object_or_raise(ProductCourseMapping, pk, active_only=True)
			serializer = ProductCourseMappingSerializer(mapping, data=request.data, partial=True)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except ProductCourseMapping.DoesNotExist:
			return Response({'detail': 'ProductCourseMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(operation_summary='Soft delete product-course mapping', responses={204: 'No Content', 404: NOT_FOUND_RESPONSE})
	def delete(self, request, pk):
		try:
			mapping = get_object_or_raise(ProductCourseMapping, pk, active_only=True)
		except ProductCourseMapping.DoesNotExist:
			return Response({'detail': 'ProductCourseMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		mapping.is_active = False
		mapping.save(update_fields=['is_active', 'updated_at'])
		return Response(status=status.HTTP_204_NO_CONTENT)
