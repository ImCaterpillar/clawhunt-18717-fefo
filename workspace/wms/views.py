from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Batch
from .serializers import BatchSerializer
@api_view(['GET'])
def batches(request,tenant_id,sku_id):
 qs=Batch.objects.filter(tenant_id=tenant_id,sku_id=sku_id).select_related('warehouse','sku').order_by('expires_at','batch_code')
 return Response({'items':BatchSerializer(qs,many=True).data})
