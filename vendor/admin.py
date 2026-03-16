from django.contrib import admin

from vendor.models import Vendor


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
	list_display = ('id', 'name', 'code', 'is_active', 'created_at', 'updated_at')
	search_fields = ('name', 'code')
	list_filter = ('is_active',)

# Register your models here.
