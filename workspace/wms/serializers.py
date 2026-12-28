from rest_framework import serializers
from .models import Batch
class BatchSerializer(serializers.ModelSerializer):
 warehouse_code=serializers.CharField(source='warehouse.code',read_only=True); sku_code=serializers.CharField(source='sku.code',read_only=True)
 class Meta:
  model=Batch; fields=['id','warehouse_id','warehouse_code','sku_id','sku_code','batch_code','expires_at','initial_qty','available_qty','reserved_qty','fulfilled_qty']
