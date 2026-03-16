from rest_framework import serializers

from product.models import Product
from vendor.models import Vendor
from vendor_product_mapping.models import VendorProductMapping


class VendorProductMappingSerializer(serializers.ModelSerializer):
    vendor_name = serializers.CharField(source='vendor.name', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    vendor = serializers.PrimaryKeyRelatedField(queryset=Vendor.objects.filter(is_active=True))
    product = serializers.PrimaryKeyRelatedField(queryset=Product.objects.filter(is_active=True))

    class Meta:
        model = VendorProductMapping
        fields = [
            'id',
            'vendor',
            'vendor_name',
            'product',
            'product_name',
            'primary_mapping',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, attrs):
        vendor = attrs.get('vendor', getattr(self.instance, 'vendor', None))
        product = attrs.get('product', getattr(self.instance, 'product', None))
        primary_mapping = attrs.get('primary_mapping', getattr(self.instance, 'primary_mapping', False))

        if vendor and product:
            duplicate_qs = VendorProductMapping.objects.filter(vendor=vendor, product=product)
            if self.instance:
                duplicate_qs = duplicate_qs.exclude(pk=self.instance.pk)
            if duplicate_qs.exists():
                raise serializers.ValidationError({'non_field_errors': ['Vendor and product mapping already exists.']})

        if primary_mapping and vendor:
            primary_qs = VendorProductMapping.objects.filter(vendor=vendor, primary_mapping=True, is_active=True)
            if self.instance:
                primary_qs = primary_qs.exclude(pk=self.instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError({'primary_mapping': 'Only one primary mapping is allowed per vendor.'})

        return attrs
