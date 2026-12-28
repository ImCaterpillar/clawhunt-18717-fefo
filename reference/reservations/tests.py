from django.test import TransactionTestCase
from rest_framework.test import APIClient
from django.utils import timezone
from datetime import timedelta
from wms.models import Tenant,Warehouse,SKU,Batch
from .models import Reservation,OutboxEvent,ReservationLine
class ReservationTests(TransactionTestCase):
 def setUp(self):
  self.t=Tenant.objects.create(code='TRES',name='Reservation Tenant'); self.w1=Warehouse.objects.create(tenant=self.t,code='W01',name='W01'); self.w2=Warehouse.objects.create(tenant=self.t,code='W02',name='W02'); self.s=SKU.objects.create(tenant=self.t,code='SKU-RES',name='SKU RES'); now=timezone.now(); Batch.objects.create(tenant=self.t,warehouse=self.w1,sku=self.s,batch_code='EARLY',expires_at=now+timedelta(days=3),initial_qty=5,available_qty=5); Batch.objects.create(tenant=self.t,warehouse=self.w2,sku=self.s,batch_code='LATE',expires_at=now+timedelta(days=10),initial_qty=8,available_qty=8)
 def test_fefo_cross_warehouse_and_idempotency(self):
  c=APIClient(); body={'tenant_id':self.t.id,'sku_id':self.s.id,'quantity':8,'idempotency_key':'order-1'}; r=c.post('/api/reservations',body,format='json'); self.assertEqual(r.status_code,201); self.assertEqual([x['batch_code'] for x in r.data['lines']],['EARLY','LATE']); r2=c.post('/api/reservations',body,format='json'); self.assertEqual(r2.status_code,200); self.assertEqual(Reservation.objects.count(),1); self.assertEqual(OutboxEvent.objects.count(),1)
 def test_release_and_fulfill_keep_invariants(self):
  c=APIClient(); b={'tenant_id':self.t.id,'sku_id':self.s.id,'quantity':4,'idempotency_key':'order-2'}; r=c.post('/api/reservations',b,format='json'); self.assertEqual(r.status_code,201); rid=r.data['id']; self.assertEqual(c.post(f'/api/reservations/{rid}/release',{'quantity':2},format='json').status_code,200); b1=Batch.objects.get(batch_code='EARLY'); self.assertEqual((b1.available_qty,b1.reserved_qty),(3,2)); self.assertEqual(ReservationLine.objects.get(reservation_id=rid).released_qty,2); self.assertEqual(c.post(f'/api/reservations/{rid}/fulfill',{'quantity':2},format='json').status_code,200); b2=Batch.objects.get(batch_code='EARLY'); self.assertEqual((b2.reserved_qty,b2.fulfilled_qty),(0,2)); self.assertEqual(ReservationLine.objects.get(reservation_id=rid).fulfilled_qty,2); self.assertEqual(Reservation.objects.get(pk=rid).status,Reservation.Status.FULFILLED); self.assertEqual(OutboxEvent.objects.filter(reservation_id=rid).count(),3)

 def test_expired_batch_is_not_allocated(self):
  from rest_framework import status
  Batch.objects.create(tenant=self.t,warehouse=self.w1,sku=self.s,batch_code='EXPIRED',expires_at=timezone.now()-timedelta(days=1),initial_qty=20,available_qty=20)
  r=APIClient().post('/api/reservations',{'tenant_id':self.t.id,'sku_id':self.s.id,'quantity':20,'idempotency_key':'expired-only'},format='json'); self.assertEqual(r.status_code,status.HTTP_409_CONFLICT)
 def test_same_key_different_payload_is_conflict(self):
  c=APIClient(); body={'tenant_id':self.t.id,'sku_id':self.s.id,'quantity':1,'idempotency_key':'same-key'}; self.assertEqual(c.post('/api/reservations',body,format='json').status_code,201); body['quantity']=2; self.assertEqual(c.post('/api/reservations',body,format='json').status_code,409)
 def test_tenant_filter_and_insufficient_inventory(self):
  other=Tenant.objects.create(code='OTHER',name='Other'); other_s=SKU.objects.create(tenant=other,code='SKU-RES',name='Other SKU'); other_w=Warehouse.objects.create(tenant=other,code='W01',name='Other W'); Batch.objects.create(tenant=other,warehouse=other_w,sku=other_s,batch_code='OTHER',expires_at=timezone.now()+timedelta(days=3),initial_qty=50,available_qty=50)
  c=APIClient(); r=c.post('/api/reservations',{'tenant_id':self.t.id,'sku_id':self.s.id,'quantity':9999,'idempotency_key':'too-many'},format='json'); self.assertEqual(r.status_code,409); cross=c.post('/api/reservations',{'tenant_id':self.t.id,'sku_id':other_s.id,'quantity':1,'idempotency_key':'cross'},format='json'); self.assertEqual(cross.status_code,404)

 def test_parallel_requests_do_not_oversell_one_batch(self):
  import concurrent.futures
  from django.db import connections
  from reservations.services import create_reservation
  Batch.objects.filter(tenant=self.t,sku=self.s).update(available_qty=0,reserved_qty=0)
  target=Batch.objects.create(tenant=self.t,warehouse=self.w1,sku=self.s,batch_code='LIMITED',expires_at=timezone.now()+timedelta(days=3),initial_qty=10,available_qty=10)
  def call(i):
   connections.close_all()
   try: create_reservation(tenant_id=self.t.id,sku_id=self.s.id,quantity=1,idempotency_key=f'parallel-{i}'); return True
   except Exception: return False
   finally: connections.close_all()
  with concurrent.futures.ThreadPoolExecutor(max_workers=32) as ex: rows=list(ex.map(call,range(32)))
  self.assertEqual(sum(rows),10); target.refresh_from_db(); self.assertEqual((target.available_qty,target.reserved_qty),(0,10))
