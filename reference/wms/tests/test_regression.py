from django.test import TestCase
from rest_framework.test import APIClient
from wms.models import Tenant,Warehouse,SKU,Batch
from django.utils import timezone
from datetime import timedelta
class WmsRegressionTests(TestCase):
 def setUp(self):
  self.t=Tenant.objects.create(code='TREG',name='Regression Tenant'); self.w=Warehouse.objects.create(tenant=self.t,code='W01',name='Warehouse 01'); self.s=SKU.objects.create(tenant=self.t,code='SKU-01',name='SKU 01'); Batch.objects.create(tenant=self.t,warehouse=self.w,sku=self.s,batch_code='B-01',expires_at=timezone.now()+timedelta(days=10),initial_qty=10,available_qty=10)
 def test_batch_query_keeps_contract(self):
  r=APIClient().get(f'/api/wms/tenants/{self.t.id}/skus/{self.s.id}/batches'); self.assertEqual(r.status_code,200); self.assertEqual(r.data['items'][0]['batch_code'],'B-01'); self.assertEqual(r.data['items'][0]['available_qty'],10)
