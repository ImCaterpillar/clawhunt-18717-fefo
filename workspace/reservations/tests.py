from django.test import TestCase
from rest_framework.test import APIClient
from wms.models import Tenant,Warehouse,SKU,Batch
from django.utils import timezone
from datetime import timedelta
class StarterReservationTests(TestCase):
 def setUp(self):
  self.t=Tenant.objects.create(code='TRES',name='Reservation Tenant'); self.w=Warehouse.objects.create(tenant=self.t,code='W01',name='W01'); self.s=SKU.objects.create(tenant=self.t,code='SKU-RES',name='SKU RES'); Batch.objects.create(tenant=self.t,warehouse=self.w,sku=self.s,batch_code='B-01',expires_at=timezone.now()+timedelta(days=3),initial_qty=5,available_qty=5)
 def test_reservation_write_is_unimplemented_in_starter(self):
  r=APIClient().post('/api/reservations',{'tenant_id':self.t.id,'sku_id':self.s.id,'quantity':1,'idempotency_key':'starter'},format='json'); self.assertEqual(r.status_code,501)
