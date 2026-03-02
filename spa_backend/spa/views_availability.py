from datetime import datetime, timedelta, time
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Service, Booking

SLOT_MINUTES = 15
OPEN_TIME = time(9, 0)
CLOSE_TIME = time(18, 0)

class AvailabilityView(APIView):
    def get(self, request):
        service_id = request.query_params.get("serviceId")
        from_str = request.query_params.get("from")
        to_str = request.query_params.get("to")
        tz = request.query_params.get("tz", "Europe/London")

        if not service_id or not from_str or not to_str:
            return Response(
                {"error": "serviceId, from, to are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            service_id = int(service_id)
            date_from = datetime.strptime(from_str, "%Y-%m-%d").date()
            date_to = datetime.strptime(to_str, "%Y-%m-%d").date()
        except ValueError:
            return Response(
                {"error": "Invalid params. Use from/to YYYY-MM-DD and numeric serviceId"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        service = Service.objects.get(id=service_id, is_active=True)

        duration = timedelta(minutes=service.duration_minutes)
        buf_before = timedelta(minutes=service.buffer_before_minutes)
        buf_after = timedelta(minutes=service.buffer_after_minutes)

        range_start = datetime.combine(date_from, time(0, 0))
        range_end = datetime.combine(date_to, time(23, 59))

        qs = Booking.objects.filter(
            start_at__lte=range_end,
            end_at__gte=range_start,
        ).exclude(status=Booking.STATUS_CANCELLED)

        now = timezone.now()
        bookings = []
        for b in qs:
            if b.status == Booking.STATUS_PENDING and b.hold_expires_at and now > b.hold_expires_at:
                continue
            bookings.append(b)

        def overlaps(a_start, a_end, b_start, b_end):
            return a_start < b_end and b_start < a_end

        days = []
        d = date_from
        while d <= date_to:
            day_start = datetime.combine(d, OPEN_TIME)
            day_end = datetime.combine(d, CLOSE_TIME)

            slots = []
            t = day_start
            while t + duration <= day_end:
                slot_start = t
                slot_end = t + duration

                check_start = slot_start - buf_before
                check_end = slot_end + buf_after

                conflict = False
                for b in bookings:
                    if overlaps(check_start, check_end, b.start_at, b.end_at):
                        conflict = True
                        break

                if not conflict:
                    slots.append(slot_start.strftime("%H:%M"))

                t += timedelta(minutes=SLOT_MINUTES)

            days.append({"date": d.strftime("%Y-%m-%d"), "slots": slots})
            d += timedelta(days=1)

        return Response({
            "tz": tz,
            "serviceId": service.id,
            "days": days
        })