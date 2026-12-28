import uuid
from django.db import models
class Tenant(models.Model):
 id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False); code=models.CharField(max_length=32,unique=True); name=models.CharField(max_length=120)
 class Meta: db_table='wms_tenant'
class Warehouse(models.Model):
 id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False); tenant=models.ForeignKey(Tenant,on_delete=models.CASCADE,related_name='warehouses'); code=models.CharField(max_length=32); name=models.CharField(max_length=120)
 class Meta:
  db_table='wms_warehouse'; constraints=[models.UniqueConstraint(fields=['tenant','code'],name='uq_warehouse_tenant_code')]
class SKU(models.Model):
 id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False); tenant=models.ForeignKey(Tenant,on_delete=models.CASCADE,related_name='skus'); code=models.CharField(max_length=64); name=models.CharField(max_length=120)
 class Meta:
  db_table='wms_sku'; constraints=[models.UniqueConstraint(fields=['tenant','code'],name='uq_sku_tenant_code')]
class Batch(models.Model):
 id=models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False); tenant=models.ForeignKey(Tenant,on_delete=models.CASCADE,related_name='batches'); warehouse=models.ForeignKey(Warehouse,on_delete=models.PROTECT,related_name='batches'); sku=models.ForeignKey(SKU,on_delete=models.PROTECT,related_name='batches'); batch_code=models.CharField(max_length=64); expires_at=models.DateTimeField(); initial_qty=models.PositiveIntegerField(); available_qty=models.IntegerField(); reserved_qty=models.IntegerField(default=0); fulfilled_qty=models.IntegerField(default=0)
 class Meta:
  db_table='wms_batch'; constraints=[models.UniqueConstraint(fields=['tenant','warehouse','sku','batch_code'],name='uq_batch_identity'),models.CheckConstraint(condition=models.Q(available_qty__gte=0),name='ck_batch_available_nonnegative'),models.CheckConstraint(condition=models.Q(reserved_qty__gte=0),name='ck_batch_reserved_nonnegative')]
