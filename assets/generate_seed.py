import os,sys,random
from datetime import timedelta
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]/'workspace'; sys.path.insert(0,str(BASE)); os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
import django; django.setup()
from django.db import transaction
from django.utils import timezone
from wms.models import Tenant,Warehouse,SKU,Batch
@transaction.atomic
def generate():
 rng=random.Random(18717); Batch.objects.all().delete(); SKU.objects.all().delete(); Warehouse.objects.all().delete(); Tenant.objects.all().delete(); now=timezone.now()
 for ti in range(3):
  t=Tenant.objects.create(code=f'T{ti+1:02d}',name=f'虚构租户 {ti+1}'); wh=[Warehouse.objects.create(tenant=t,code=f'W{ti+1:02d}{wi+1:02d}',name=f'仓库 {ti+1}-{wi+1}') for wi in range(4)]; skus=[SKU.objects.create(tenant=t,code=f'SKU-{ti+1:02d}-{si+1:03d}',name=f'虚构商品 {ti+1}-{si+1}') for si in range(20)]
  for si,s in enumerate(skus):
   for bi in range(30):
    w=wh[(si+bi)%4]; qty=100+rng.randrange(0,50); exp=now+timedelta(days=1+((si*30+bi)%365)); Batch.objects.create(tenant=t,warehouse=w,sku=s,batch_code=f'B-{ti+1:02d}-{si+1:03d}-{bi+1:02d}',expires_at=exp,initial_qty=qty,available_qty=qty)
 return {'tenants':Tenant.objects.count(),'warehouses':Warehouse.objects.count(),'skus':SKU.objects.count(),'batches':Batch.objects.count()}
if __name__=='__main__': print(generate())
