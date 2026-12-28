from django.urls import path
from .views import batches
urlpatterns=[path('tenants/<uuid:tenant_id>/skus/<uuid:sku_id>/batches',batches)]
