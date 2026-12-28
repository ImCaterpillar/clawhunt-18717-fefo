import hashlib,json
from django.db import transaction,IntegrityError
from django.db.models import F
from django.utils import timezone
from rest_framework.exceptions import APIException,NotFound,ValidationError
from wms.models import Tenant,SKU,Batch
from .models import Reservation,ReservationLine,OutboxEvent
class Conflict(APIException): status_code=409; default_code='conflict'
def fingerprint(tenant_id,sku_id,quantity):
 raw=json.dumps({'tenant_id':str(tenant_id),'sku_id':str(sku_id),'quantity':int(quantity)},sort_keys=True).encode(); return hashlib.sha256(raw).hexdigest()
def _payload(r):
 return {'id':str(r.id),'tenant_id':str(r.tenant_id),'sku_id':str(r.sku_id),'status':r.status,'requested_qty':r.requested_qty,'reserved_qty':r.reserved_qty,'lines':[{'batch_id':str(x.batch_id),'warehouse_id':str(x.batch.warehouse_id),'batch_code':x.batch.batch_code,'quantity':x.quantity,'released_qty':x.released_qty,'fulfilled_qty':x.fulfilled_qty,'expires_at':x.batch.expires_at.isoformat()} for x in r.lines.select_related('batch').order_by('batch__expires_at','batch__batch_code')]}
def create_reservation(*,tenant_id,sku_id,quantity,idempotency_key):
    if int(quantity)<=0: raise ValidationError({'quantity':'must be positive'})
    fp=fingerprint(tenant_id,sku_id,quantity)
    try:
        with transaction.atomic():
            tenant=Tenant.objects.filter(id=tenant_id).first(); sku=SKU.objects.filter(id=sku_id,tenant_id=tenant_id).first()
            if not tenant or not sku: raise NotFound('tenant or sku not found')
            existing=Reservation.objects.filter(tenant_id=tenant_id,idempotency_key=idempotency_key).first()
            if existing:
                if existing.request_fingerprint!=fp: raise Conflict('idempotency key reused with different request')
                return existing,False
            batches=list(Batch.objects.select_for_update().filter(tenant_id=tenant_id,sku_id=sku_id,available_qty__gt=0,expires_at__gt=timezone.now()).order_by('expires_at','batch_code'))
            remaining=int(quantity); chosen=[]
            for b in batches:
                take=min(remaining,b.available_qty)
                if take: chosen.append((b,take)); remaining-=take
                if remaining==0: break
            if remaining: raise Conflict('insufficient unexpired inventory')
            r=Reservation.objects.create(tenant=tenant,sku=sku,idempotency_key=idempotency_key,request_fingerprint=fp,requested_qty=quantity,reserved_qty=quantity,status=Reservation.Status.ACTIVE)
            for b,take in chosen:
                Batch.objects.filter(pk=b.pk).update(available_qty=F('available_qty')-take,reserved_qty=F('reserved_qty')+take); ReservationLine.objects.create(reservation=r,batch=b,quantity=take)
            OutboxEvent.objects.create(reservation=r,event_type='reservation.created',sequence=1,payload=_payload(r)); return r,True
    except IntegrityError:
        existing=Reservation.objects.filter(tenant_id=tenant_id,idempotency_key=idempotency_key).first()
        if existing and existing.request_fingerprint==fp: return existing,False
        raise Conflict('idempotency key reused with different request')
def _change(reservation,quantity,kind):
 with transaction.atomic():
  r=Reservation.objects.select_for_update().get(pk=reservation.pk); lines=list(r.lines.select_for_update().select_related('batch').order_by('batch__expires_at','batch__batch_code')); outstanding=sum(x.quantity-x.released_qty-x.fulfilled_qty for x in lines); qty=outstanding if quantity is None else int(quantity)
  if qty<=0 or qty>outstanding: raise ValidationError({'quantity':'outside outstanding amount'})
  rem=qty
  for line in lines:
   avail=line.quantity-line.released_qty-line.fulfilled_qty; take=min(rem,avail)
   if not take: continue
   if kind=='release': Batch.objects.filter(pk=line.batch_id).update(available_qty=F('available_qty')+take,reserved_qty=F('reserved_qty')-take); line.released_qty+=take
   else: Batch.objects.filter(pk=line.batch_id).update(reserved_qty=F('reserved_qty')-take,fulfilled_qty=F('fulfilled_qty')+take); line.fulfilled_qty+=take
   line.save(update_fields=['released_qty','fulfilled_qty']); rem-=take
   if not rem: break
  now_out=sum(x.quantity-x.released_qty-x.fulfilled_qty for x in lines); r.status=Reservation.Status.ACTIVE if now_out else (Reservation.Status.RELEASED if kind=='release' else Reservation.Status.FULFILLED); r.save(update_fields=['status','updated_at']); seq=(r.events.order_by('-sequence').values_list('sequence',flat=True).first() or 0)+1; OutboxEvent.objects.create(reservation=r,event_type=f'reservation.{kind}',sequence=seq,payload={'quantity':qty,'reservation_id':str(r.id)}); return r
def release_reservation(reservation,quantity=None): return _change(reservation,quantity,'release')
def fulfill_reservation(reservation,quantity=None): return _change(reservation,quantity,'fulfill')
