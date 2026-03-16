# Modular Entity and Mapping System (APIView Only)

## Project Overview

This project is a Django REST Framework backend implementing a modular entity and mapping system using **APIView only** (no ViewSets, no GenericAPIView, no Mixins, no Routers).

Master entities:
- Vendor
- Product
- Course
- Certification

Mappings:
- Vendor -> Product
- Product -> Course
- Course -> Certification

Documentation:
- Swagger UI: `/swagger/`
- ReDoc: `/redoc/`

---

## Tech Stack

- Django
- Django REST Framework
- drf-yasg
- SQLite (default)

---

## Installation Steps

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install django djangorestframework drf-yasg
```

---

## Project Creation Commands

```bash
django-admin startproject config .
python manage.py startapp common
python manage.py startapp vendor
python manage.py startapp product
python manage.py startapp course
python manage.py startapp certification
python manage.py startapp vendor_product_mapping
python manage.py startapp product_course_mapping
python manage.py startapp course_certification_mapping
```

---

## Folder Structure

```text
.
├── config/
├── common/
│   └── management/commands/seed_data.py
├── vendor/
├── product/
├── course/
├── certification/
├── vendor_product_mapping/
├── product_course_mapping/
├── course_certification_mapping/
├── postman_collection.json
├── manage.py
└── README.md
```

Each business app contains:
- `models.py`
- `serializers.py`
- `views.py`
- `urls.py`
- `admin.py`

---

## Migrations and Runserver

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

---

## Seed Sample Data

```bash
python manage.py seed_data
```

---

## API Endpoints

### Master APIs

- `GET /api/vendors/`
- `POST /api/vendors/`
- `GET /api/vendors/<id>/`
- `PUT /api/vendors/<id>/`
- `PATCH /api/vendors/<id>/`
- `DELETE /api/vendors/<id>/`

- `GET /api/products/`
- `POST /api/products/`
- `GET /api/products/<id>/`
- `PUT /api/products/<id>/`
- `PATCH /api/products/<id>/`
- `DELETE /api/products/<id>/`

- `GET /api/courses/`
- `POST /api/courses/`
- `GET /api/courses/<id>/`
- `PUT /api/courses/<id>/`
- `PATCH /api/courses/<id>/`
- `DELETE /api/courses/<id>/`

- `GET /api/certifications/`
- `POST /api/certifications/`
- `GET /api/certifications/<id>/`
- `PUT /api/certifications/<id>/`
- `PATCH /api/certifications/<id>/`
- `DELETE /api/certifications/<id>/`

### Mapping APIs

- `GET /api/vendor-product-mappings/`
- `POST /api/vendor-product-mappings/`
- `GET /api/vendor-product-mappings/<id>/`
- `PUT /api/vendor-product-mappings/<id>/`
- `PATCH /api/vendor-product-mappings/<id>/`
- `DELETE /api/vendor-product-mappings/<id>/`

- `GET /api/product-course-mappings/`
- `POST /api/product-course-mappings/`
- `GET /api/product-course-mappings/<id>/`
- `PUT /api/product-course-mappings/<id>/`
- `PATCH /api/product-course-mappings/<id>/`
- `DELETE /api/product-course-mappings/<id>/`

- `GET /api/course-certification-mappings/`
- `POST /api/course-certification-mappings/`
- `GET /api/course-certification-mappings/<id>/`
- `PUT /api/course-certification-mappings/<id>/`
- `PATCH /api/course-certification-mappings/<id>/`
- `DELETE /api/course-certification-mappings/<id>/`

---

## Filtering Examples

- `GET /api/products/?vendor_id=1`
- `GET /api/courses/?product_id=2`
- `GET /api/certifications/?course_id=3`

Additional optional filters are available in mapping list endpoints.

---

## Validation Rules Implemented

- Required fields
- Unique `code` for master entities
- Duplicate mapping prevention (`vendor+product`, `product+course`, `course+certification`)
- Foreign key validation using active querysets
- Exactly one `primary_mapping=True` per parent entity

---

## Soft Delete Behavior

`DELETE` endpoints perform soft delete by setting `is_active=False`.

List endpoints return active records by default and can include inactive records using:

- `?include_inactive=true`

---

## Swagger Usage

After running the server:
- Swagger UI: `http://127.0.0.1:8000/swagger/`
- ReDoc: `http://127.0.0.1:8000/redoc/`

Swagger includes request bodies, response schemas, query parameters, and common error responses.

---

## Postman

Import `postman_collection.json` from project root. Set `base_url` variable to your host.
