from django.db import models

from common.models import TimeStampedSoftDeleteModel
from product.models import Product
from vendor.models import Vendor


class VendorProductMapping(TimeStampedSoftDeleteModel):
	vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE, related_name='product_mappings')
	product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='vendor_mappings')
	primary_mapping = models.BooleanField(default=False)

	class Meta:
		ordering = ['id']
		constraints = [
			models.UniqueConstraint(fields=['vendor', 'product'], name='unique_vendor_product_mapping')
		]

	def __str__(self):
		return f"{self.vendor.code} -> {self.product.code}"

# Create your models here.
