from drf_yasg import openapi
from drf_yasg.utils import swagger_auto_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from certification.models import Certification
from certification.serializers import CertificationSerializer
from common.swagger import NOT_FOUND_RESPONSE, VALIDATION_ERROR_RESPONSE
from common.utils import get_object_or_raise, parse_bool_query_param


class CertificationListCreateAPIView(APIView):
	@swagger_auto_schema(
		operation_summary='List certifications',
		manual_parameters=[
			openapi.Parameter('course_id', openapi.IN_QUERY, description='Filter certifications by course id', type=openapi.TYPE_INTEGER),
			openapi.Parameter('include_inactive', openapi.IN_QUERY, description='Set true to include soft-deleted records', type=openapi.TYPE_BOOLEAN),
		],
		responses={200: CertificationSerializer(many=True)},
	)
	def get(self, request):
		include_inactive = parse_bool_query_param(request.query_params.get('include_inactive'), default=False)
		queryset = Certification.objects.all() if include_inactive else Certification.objects.filter(is_active=True)

		course_id = request.query_params.get('course_id')
		if course_id:
			queryset = queryset.filter(course_mappings__course_id=course_id, course_mappings__is_active=True).distinct()

		serializer = CertificationSerializer(queryset, many=True)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Create certification',
		request_body=CertificationSerializer,
		responses={201: CertificationSerializer(), 400: VALIDATION_ERROR_RESPONSE},
	)
	def post(self, request):
		try:
			serializer = CertificationSerializer(data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_201_CREATED)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)


class CertificationDetailAPIView(APIView):
	@swagger_auto_schema(operation_summary='Retrieve certification', responses={200: CertificationSerializer(), 404: NOT_FOUND_RESPONSE})
	def get(self, request, pk):
		try:
			certification = get_object_or_raise(Certification, pk, active_only=True)
		except Certification.DoesNotExist:
			return Response({'detail': 'Certification not found.'}, status=status.HTTP_404_NOT_FOUND)
		serializer = CertificationSerializer(certification)
		return Response(serializer.data, status=status.HTTP_200_OK)

	@swagger_auto_schema(
		operation_summary='Update certification',
		request_body=CertificationSerializer,
		responses={200: CertificationSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def put(self, request, pk):
		try:
			certification = get_object_or_raise(Certification, pk, active_only=True)
			serializer = CertificationSerializer(certification, data=request.data)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except Certification.DoesNotExist:
			return Response({'detail': 'Certification not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(
		operation_summary='Partial update certification',
		request_body=CertificationSerializer,
		responses={200: CertificationSerializer(), 400: VALIDATION_ERROR_RESPONSE, 404: NOT_FOUND_RESPONSE},
	)
	def patch(self, request, pk):
		try:
			certification = get_object_or_raise(Certification, pk, active_only=True)
			serializer = CertificationSerializer(certification, data=request.data, partial=True)
			serializer.is_valid(raise_exception=True)
			serializer.save()
			return Response(serializer.data, status=status.HTTP_200_OK)
		except Certification.DoesNotExist:
			return Response({'detail': 'Certification not found.'}, status=status.HTTP_404_NOT_FOUND)
		except ValidationError as exc:
			return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

	@swagger_auto_schema(operation_summary='Soft delete certification', responses={204: 'No Content', 404: NOT_FOUND_RESPONSE})
	def delete(self, request, pk):
		try:
			certification = get_object_or_raise(Certification, pk, active_only=True)
		except Certification.DoesNotExist:
			return Response({'detail': 'Certification not found.'}, status=status.HTTP_404_NOT_FOUND)
		certification.is_active = False
		certification.save(update_fields=['is_active', 'updated_at'])
		return Response(status=status.HTTP_204_NO_CONTENT)
