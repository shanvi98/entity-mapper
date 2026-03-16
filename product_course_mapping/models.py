from django.db import models

from common.models import TimeStampedSoftDeleteModel
from course.models import Course
from product.models import Product


class ProductCourseMapping(TimeStampedSoftDeleteModel):
	product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='course_mappings')
	course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='product_mappings')
	primary_mapping = models.BooleanField(default=False)

	class Meta:
		ordering = ['id']
		constraints = [
			models.UniqueConstraint(fields=['product', 'course'], name='unique_product_course_mapping')
		]

	def __str__(self):
		return f"{self.product.code} -> {self.course.code}"

# Create your models here.
