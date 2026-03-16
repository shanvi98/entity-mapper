from django.db import models

from certification.models import Certification
from common.models import TimeStampedSoftDeleteModel
from course.models import Course


class CourseCertificationMapping(TimeStampedSoftDeleteModel):
	course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='certification_mappings')
	certification = models.ForeignKey(
		Certification,
		on_delete=models.CASCADE,
		related_name='course_mappings',
	)
	primary_mapping = models.BooleanField(default=False)

	class Meta:
		ordering = ['id']
		constraints = [
			models.UniqueConstraint(
				fields=['course', 'certification'],
				name='unique_course_certification_mapping',
			)
		]

	def __str__(self):
		return f"{self.course.code} -> {self.certification.code}"

# Create your models here.
