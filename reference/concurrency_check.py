import os,sys,concurrent.futures
from pathlib import Path
BASE=Path(__file__).resolve().parent; sys.path.insert(0,str(BASE)); os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
import django; django.setup()
from django.db import connections
from wms.models import Tenant,SKU,Batch
from reservations.models import Reservation
from reservations.services import create_reservation
t=Tenant.objects.order_by('code').first(); sku=SKU.objects.filter(tenant=t).order_by('code').first()
def call(i,key,qty=1):
 connections.close_all()
 try:
  r,created=create_reservation(tenant_id=t.id,sku_id=sku.id,quantity=qty,idempotency_key=key); return str(r.id),created,None
 except Exception as e: return None,False,type(e).__name__
with concurrent.futures.ThreadPoolExecutor(max_workers=32) as ex:
 rows=list(ex.map(lambda i:call(i,f'parallel-{i}'),range(32)))
assert sum(1 for x in rows if x[2] is None)==32, rows
assert Reservation.objects.filter(tenant=t,idempotency_key__startswith='parallel-').count()==32
key='same-key-50'
with concurrent.futures.ThreadPoolExecutor(max_workers=32) as ex:
 same=list(ex.map(lambda i:call(i,key),range(50)))
assert all(x[2] is None for x in same),same
assert Reservation.objects.filter(tenant=t,idempotency_key=key).count()==1
print({'parallel_32_success':32,'same_key_50_reservations':1})
