from datetime import datetime, timedelta
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Service, Booking
from .serializers import BookingCreateSerializer, BookingRescheduleSerializer

class BookingCreateHoldView(APIView):
    def post(self, request):
        s = BookingCreateSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        data = s.validated_data

        service = Service.objects.get(id=data["serviceId"], is_active=True)

        start_naive = datetime.combine(data["date"], datetime.strptime(data["time"], "%H:%M").time())
        end_naive = start_naive + timedelta(minutes=service.duration_minutes)

        booking = Booking(
            service=service,
            start_at=start_naive,
            end_at=end_naive,
            status=Booking.STATUS_PENDING,
            customer_name=data["customerName"],
            email=data["email"],
            phone=data["phone"],
            notes=data.get("notes", ""),
        )
        booking.set_hold_10_minutes()
        booking.save()

        return Response(
            {
                "bookingId": booking.id,
                "status": booking.status,
                "holdExpiresAt": booking.hold_expires_at,
                "startAt": booking.start_at,
                "endAt": booking.end_at,
            },
            status=status.HTTP_201_CREATED,
        )
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

@api_view(["POST"])
def confirm_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    if booking.status != Booking.STATUS_PENDING:
        return Response({"error": "Only PENDING bookings can be confirmed"}, status=status.HTTP_400_BAD_REQUEST)

    if booking.hold_expires_at and timezone.now() > booking.hold_expires_at:
        return Response({"error": "Hold expired. Create a new booking."}, status=status.HTTP_400_BAD_REQUEST)

    booking.status = Booking.STATUS_CONFIRMED
    booking.save()

    return Response({"bookingId": booking.id, "status": booking.status})
from rest_framework.generics import RetrieveAPIView
from rest_framework.serializers import ModelSerializer

class BookingDetailSerializer(ModelSerializer):
    class Meta:
        model = Booking
        fields = "__all__"


class BookingDetailView(RetrieveAPIView):
    queryset = Booking.objects.all()
    serializer_class = BookingDetailSerializer

from rest_framework.decorators import api_view
from django.shortcuts import get_object_or_404

@api_view(["POST"])
def confirm_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    if booking.status != Booking.STATUS_PENDING:
        return Response(
            {"error": "Only PENDING bookings can be confirmed"},
            status=status.HTTP_400_BAD_REQUEST
        )

    booking.status = Booking.STATUS_CONFIRMED
    booking.save()

    return Response({
        "bookingId": booking.id,
        "status": booking.status
    })
@api_view(["POST"])
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    if booking.status == Booking.STATUS_CANCELLED:
        return Response(
            {"error": "Booking already cancelled"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    booking.status = Booking.STATUS_CANCELLED
    booking.save()

    return Response({"bookingId": booking.id, "status": booking.status})
@api_view(["POST"])
def reschedule_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)

    if booking.status == Booking.STATUS_CANCELLED:
        return Response(
            {"error": "Cannot reschedule a cancelled booking"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    s = BookingRescheduleSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    data = s.validated_data

    service = booking.service

    start_naive = datetime.combine(
        data["date"],
        datetime.strptime(data["time"], "%H:%M").time()
    )
    end_naive = start_naive + timedelta(minutes=service.duration_minutes)

    booking.start_at = start_naive
    booking.end_at = end_naive

    if booking.status == Booking.STATUS_PENDING:
        booking.set_hold_10_minutes()

    booking.save()

    return Response({
        "bookingId": booking.id,
        "status": booking.status,
        "startAt": booking.start_at,
        "endAt": booking.end_at,
    })