from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from common.swagger import NOT_FOUND_RESPONSE, VALIDATION_ERROR_RESPONSE
from common.utils import get_object_or_raise, parse_bool_query_param
from course_certification_mapping.models import CourseCertificationMapping
from course_certification_mapping.serializers import CourseCertificationMappingSerializer


class CourseCertificationMappingListCreateAPIView(APIView):
	@swagger_auto_schema(
		operation_summary='List course-certification mappings',
		manual_parameters=[
			openapi.Parameter('course_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter by course id'),
			openapi.Parameter('certification_id', openapi.IN_QUERY, type=openapi.TYPE_INTEGER, description='Filter by certification id'),
			openapi.Parameter('include_inactive', openapi.IN_QUERY, type=openapi.TYPE_BOOLEAN, description='Set true to include soft-deleted records'),
		],
		responses={200: CourseCertificationMappingSerializer(many=True)},
	)
	def get(self, request):
		include_inactive = parse_bool_query_param(request.query_params.get('include_inactive'), default=False)
		queryset = CourseCertificationMapping.objects.all() if include_inactive else CourseCertificationMapping.objects.filter(is_active=True)

		course_id = request.query_params.get('course_id')
		certification_id = request.query_params.get('certification_id')
		if course_id:
			queryset = queryset.filter(course_id=course_id)
		if certification_id:
			queryset = queryset.filter(certification_id=certification_id)

		serializer = CourseCertificationMappingSerializer(queryset, many=True)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Create course-certification mapping',
		request_body=CourseCertificationMappingSerializer,
		responses={201: CourseCertificationMappingSerializer(), 400: VALIDATION_ERROR_RESPONSE},
	)
	def post(self, request):
		try:
			serializer = CourseCertificationMappingSerializer(data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_201_CREATED)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)


class CourseCertificationMappingDetailAPIView(APIView):
	@swagger_auto_schema(
		operation_summary='Retrieve course-certification mapping',
		responses={200: CourseCertificationMappingSerializer(), 404: NOT_FOUND_RESPONSE},
	)
	def get(self, request, pk):
		try:
			mapping = get_object_or_raise(CourseCertificationMapping, pk, active_only=True)
		except CourseCertificationMapping.DoesNotExist:
			return Response({'detail': 'CourseCertificationMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		serializer = CourseCertificationMappingSerializer(mapping)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Update course-certification mapping',
		request_body=CourseCertificationMappingSerializer,
		responses={200: CourseCertificationMappingSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def put(self, request, pk):
		try:
			mapping = get_object_or_raise(CourseCertificationMapping, pk, active_only=True)
			serializer = CourseCertificationMappingSerializer(mapping, data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except CourseCertificationMapping.DoesNotExist:
			return Response({'detail': 'CourseCertificationMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(
		operation_summary='Partial update course-certification mapping',
		request_body=CourseCertificationMappingSerializer,
		responses={200: CourseCertificationMappingSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def patch(self, request, pk):
		try:
			mapping = get_object_or_raise(CourseCertificationMapping, pk, active_only=True)
			serializer = CourseCertificationMappingSerializer(mapping, data=request.data, partial=True)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except CourseCertificationMapping.DoesNotExist:
			return Response({'detail': 'CourseCertificationMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(operation_summary='Soft delete course-certification mapping', responses={204: 'No Content', 404: NOT_FOUND_RESPONSE})
	def delete(self, request, pk):
		try:
			mapping = get_object_or_raise(CourseCertificationMapping, pk, active_only=True)
		except CourseCertificationMapping.DoesNotExist:
			return Response({'detail': 'CourseCertificationMapping not found.'}, status=status.HTTP_404_NOT_FOUND)
		mapping.is_active = False
		mapping.save(update_fields=['is_active', 'updated_at'])
		return Response(status=status.HTTP_204_NO_CONTENT)
