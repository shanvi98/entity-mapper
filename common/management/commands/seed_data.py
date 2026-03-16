from django.core.management.base import BaseCommand

from certification.models import Certification
from course.models import Course
from course_certification_mapping.models import CourseCertificationMapping
from product.models import Product
from product_course_mapping.models import ProductCourseMapping
from vendor.models import Vendor
from vendor_product_mapping.models import VendorProductMapping


class Command(BaseCommand):
    help = 'Seed sample data for all master entities and mappings.'

    def handle(self, *args, **options):
        vendor_1, _ = Vendor.objects.get_or_create(
            code='VEND-001',
            defaults={'name': 'Vendor A', 'description': 'Primary sample vendor', 'is_active': True},
        )
        vendor_2, _ = Vendor.objects.get_or_create(
            code='VEND-002',
            defaults={'name': 'Vendor B', 'description': 'Secondary sample vendor', 'is_active': True},
        )

        product_1, _ = Product.objects.get_or_create(
            code='PROD-001',
            defaults={'name': 'Product A', 'description': 'Primary sample product', 'is_active': True},
        )
        product_2, _ = Product.objects.get_or_create(
            code='PROD-002',
            defaults={'name': 'Product B', 'description': 'Secondary sample product', 'is_active': True},
        )

        course_1, _ = Course.objects.get_or_create(
            code='CRS-001',
            defaults={'name': 'Course A', 'description': 'Primary sample course', 'is_active': True},
        )
        course_2, _ = Course.objects.get_or_create(
            code='CRS-002',
            defaults={'name': 'Course B', 'description': 'Secondary sample course', 'is_active': True},
        )

        cert_1, _ = Certification.objects.get_or_create(
            code='CERT-001',
            defaults={'name': 'Certification A', 'description': 'Primary sample certification', 'is_active': True},
        )
        cert_2, _ = Certification.objects.get_or_create(
            code='CERT-002',
            defaults={'name': 'Certification B', 'description': 'Secondary sample certification', 'is_active': True},
        )

        VendorProductMapping.objects.get_or_create(
            vendor=vendor_1,
            product=product_1,
            defaults={'primary_mapping': True, 'is_active': True},
        )
        VendorProductMapping.objects.get_or_create(
            vendor=vendor_2,
            product=product_2,
            defaults={'primary_mapping': True, 'is_active': True},
        )

        ProductCourseMapping.objects.get_or_create(
            product=product_1,
            course=course_1,
            defaults={'primary_mapping': True, 'is_active': True},
        )
        ProductCourseMapping.objects.get_or_create(
            product=product_2,
            course=course_2,
            defaults={'primary_mapping': True, 'is_active': True},
        )

        CourseCertificationMapping.objects.get_or_create(
            course=course_1,
            certification=cert_1,
            defaults={'primary_mapping': True, 'is_active': True},
        )
        CourseCertificationMapping.objects.get_or_create(
            course=course_2,
            certification=cert_2,
            defaults={'primary_mapping': True, 'is_active': True},
        )

        self.stdout.write(self.style.SUCCESS('Seed data created successfully.'))
