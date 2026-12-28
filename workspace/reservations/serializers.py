from rest_framework import serializers
class CreateReservationSerializer(serializers.Serializer):
 tenant_id=serializers.UUIDField(); sku_id=serializers.UUIDField(); quantity=serializers.IntegerField(min_value=1); idempotency_key=serializers.CharField(max_length=128)
class ChangeReservationSerializer(serializers.Serializer):
 quantity=serializers.IntegerField(min_value=1,required=False)
