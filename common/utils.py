def parse_bool_query_param(raw_value, default=False):
    if raw_value is None:
        return default
    return str(raw_value).strip().lower() in {'1', 'true', 'yes', 'y'}


def get_object_or_raise(model_class, object_id, active_only=True):
    queryset = model_class.objects
    if active_only and hasattr(model_class, 'is_active'):
        queryset = queryset.filter(is_active=True)
    return queryset.get(pk=object_id)
