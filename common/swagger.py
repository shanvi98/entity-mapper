from drf_yasg import openapi

ERROR_DETAIL_SCHEMA = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={'detail': openapi.Schema(type=openapi.TYPE_STRING)},
)

VALIDATION_ERROR_SCHEMA = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    additional_properties=openapi.Schema(type=openapi.TYPE_ARRAY, items=openapi.Items(type=openapi.TYPE_STRING)),
)

NOT_FOUND_RESPONSE = openapi.Response('Not found', ERROR_DETAIL_SCHEMA)
VALIDATION_ERROR_RESPONSE = openapi.Response('Validation error', VALIDATION_ERROR_SCHEMA)
