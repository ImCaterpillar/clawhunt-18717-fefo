from django.urls import path
from .views import create,release,fulfill
urlpatterns=[path('',create),path('<uuid:reservation_id>/release',release),path('<uuid:reservation_id>/fulfill',fulfill)]
