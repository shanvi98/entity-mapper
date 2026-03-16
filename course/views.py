from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from common.swagger import NOT_FOUND_RESPONSE, VALIDATION_ERROR_RESPONSE
from common.utils import get_object_or_raise, parse_bool_query_param
from course.models import Course
from course.serializers import CourseSerializer


class CourseListCreateAPIView(APIView):
	@swagger_auto_schema(
		operation_summary='List courses',
		manual_parameters=[
			openapi.Parameter('product_id', openapi.IN_QUERY, description='Filter courses by product id', type=openapi.TYPE_INTEGER),
			openapi.Parameter('include_inactive', openapi.IN_QUERY, description='Set true to include soft-deleted records', type=openapi.TYPE_BOOLEAN),
		],
		responses={200: CourseSerializer(many=True)},
	)
	def get(self, request):
		include_inactive = parse_bool_query_param(request.query_params.get('include_inactive'), default=False)
		queryset = Course.objects.all() if include_inactive else Course.objects.filter(is_active=True)

		product_id = request.query_params.get('product_id')
		if product_id:
			queryset = queryset.filter(product_mappings__product_id=product_id, product_mappings__is_active=True).distinct()

		serializer = CourseSerializer(queryset, many=True)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Create course',
		request_body=CourseSerializer,
		responses={201: CourseSerializer(), 400: VALIDATION_ERROR_RESPONSE},
	)
	def post(self, request):
		try:
			serializer = CourseSerializer(data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_201_CREATED)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)


class CourseDetailAPIView(APIView):
	@swagger_auto_schema(operation_summary='Retrieve course', responses={200: CourseSerializer(), 404: NOT_FOUND_RESPONSE})
	def get(self, request, pk):
		try:
			course = get_object_or_raise(Course, pk, active_only=True)
		except Course.DoesNotExist:
			return Response({'detail': 'Course not found.'}, status=status.HTTP_404_NOT_FOUND)
		serializer = CourseSerializer(course)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Update course',
		request_body=CourseSerializer,
		responses={200: CourseSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def put(self, request, pk):
		try:
			course = get_object_or_raise(Course, pk, active_only=True)
			serializer = CourseSerializer(course, data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except Course.DoesNotExist:
			return Response({'detail': 'Course not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(
		operation_summary='Partial update course',
		request_body=CourseSerializer,
		responses={200: CourseSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def patch(self, request, pk):
		try:
			course = get_object_or_raise(Course, pk, active_only=True)
			serializer = CourseSerializer(course, data=request.data, partial=True)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except Course.DoesNotExist:
			return Response({'detail': 'Course not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(operation_summary='Soft delete course', responses={204: 'No Content', 404: NOT_FOUND_RESPONSE})
	def delete(self, request, pk):
		try:
			course = get_object_or_raise(Course, pk, active_only=True)
		except Course.DoesNotExist:
			return Response({'detail': 'Course not found.'}, status=status.HTTP_404_NOT_FOUND)
		course.is_active = False
		course.save(update_fields=['is_active', 'updated_at'])
		return Response(status=status.HTTP_204_NO_CONTENT)
