from rest_framework import serializers

from course.models import Course
from product.models import Product
from product_course_mapping.models import ProductCourseMapping


class ProductCourseMappingSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    course_name = serializers.CharField(source='course.name', read_only=True)

    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.filter(is_active=True))
    course = serializers.PrimaryKeyRelatedField(queryset=Course.objects.filter(is_active=True))

    class Meta:
        model = ProductCourseMapping
        fields = [
            'id',
            'product',
            'product_name',
            'course',
            'course_name',
            'primary_mapping',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        product = attrs.get('product', getattr(self.instance, 'product', None))
        course = attrs.get('course', getattr(self.instance, 'course', None))
        primary_mapping = attrs.get('primary_mapping', getattr(self.instance, 'primary_mapping', False))

        if product and course:
            duplicate_qs = ProductCourseMapping.objects.filter(product=product, course=course)
            if self.instance:
                duplicate_qs = duplicate_qs.exclude(pk=self.instance.pk)
            if duplicate_qs.exists():
                raise serializers.ValidationError({'non_field_errors': ['Product and course mapping already exists.']})

        if primary_mapping and product:
            primary_qs = ProductCourseMapping.objects.filter(product=product, primary_mapping=True, is_active=True)
            if self.instance:
                primary_qs = primary_qs.exclude(pk=self.instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError({'primary_mapping': 'Only one primary mapping is allowed per product.'})

        return attrs
