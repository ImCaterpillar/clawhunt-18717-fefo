import uuid
from django.db import models
from wms.models import Tenant,SKU,Batch
class Reservation(models.Model):
 class Status(models.TextChoices): ACTIVE='ACTIVE'; PARTIAL='PARTIAL'; RELEASED='RELEASED'; FULFILLED='FULFILLED'; EXPIRED='EXPIRED'
 id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False); tenant=models.ForeignKey(Tenant,on_delete=models.CASCADE,related_name='reservations'); sku=models.ForeignKey(SKU,on_delete=models.PROTECT,related_name='reservations'); idempotency_key=models.CharField(max_length=128); request_fingerprint=models.CharField(max_length=64); requested_qty=models.PositiveIntegerField(); reserved_qty=models.PositiveIntegerField(default=0); status=models.CharField(max_length=16,choices=Status.choices,default=Status.ACTIVE); created_at=models.DateTimeField(auto_now_add=True); updated_at=models.DateTimeField(auto_now=True)
 class Meta:
  db_table='reservation'; constraints=[models.UniqueConstraint(fields=['tenant','idempotency_key'],name='uq_reservation_tenant_idempotency')]
class ReservationLine(models.Model):
 id=models.BigAutoField(primary_key=True); reservation=models.ForeignKey(Reservation,on_delete=models.PROTECT,related_name='lines'); batch=models.ForeignKey(Batch,on_delete=models.PROTECT,related_name='reservation_lines'); quantity=models.PositiveIntegerField(); released_qty=models.PositiveIntegerField(default=0); fulfilled_qty=models.PositiveIntegerField(default=0)
 class Meta:
  db_table='reservation_line'; constraints=[models.UniqueConstraint(fields=['reservation','batch'],name='uq_reservation_batch')]
class OutboxEvent(models.Model):
 id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False); reservation=models.ForeignKey(Reservation,on_delete=models.PROTECT,related_name='events'); event_type=models.CharField(max_length=32); sequence=models.PositiveIntegerField(); payload=models.JSONField(); created_at=models.DateTimeField(auto_now_add=True)
 class Meta:
  db_table='reservation_outbox'; constraints=[models.UniqueConstraint(fields=['reservation','sequence'],name='uq_event_reservation_sequence')]
