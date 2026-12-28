from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import CreateReservationSerializer,ChangeReservationSerializer
from .models import Reservation
from .services import create_reservation,release_reservation,fulfill_reservation,_payload
@api_view(['POST'])
def create(request):
 s=CreateReservationSerializer(data=request.data); s.is_valid(raise_exception=True); r,created=create_reservation(**s.validated_data); return Response(_payload(r),status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
@api_view(['POST'])
def release(request,reservation_id):
 s=ChangeReservationSerializer(data=request.data); s.is_valid(raise_exception=True); r=Reservation.objects.get(pk=reservation_id); return Response(_payload(release_reservation(r,s.validated_data.get('quantity'))))
@api_view(['POST'])
def fulfill(request,reservation_id):
 s=ChangeReservationSerializer(data=request.data); s.is_valid(raise_exception=True); r=Reservation.objects.get(pk=reservation_id); return Response(_payload(fulfill_reservation(r,s.validated_data.get('quantity'))))
