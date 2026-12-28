from django.urls import include,path
from django.http import JsonResponse
from django.db import connection
def health(request):
 with connection.cursor() as c: c.execute('SELECT 1')
 return JsonResponse({'status':'ok','database':'ok'})
urlpatterns=[path('api/health',health),path('api/wms/',include('wms.urls')),path('api/reservations/',include('reservations.urls')),path('api/reservations',include('reservations.urls'))]
