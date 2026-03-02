from datetime import datetime
from rest_framework import serializers
from .models import Service

class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = [
            "id",
            "name",
            "duration_minutes",
            "price",
            "buffer_before_minutes",
            "buffer_after_minutes",
            "is_active",
        ]



from django.utils import timezone
from datetime import datetime, timedelta
from .models import Booking

class BookingCreateSerializer(serializers.Serializer):
    serviceId = serializers.IntegerField()
    date = serializers.DateField()      # YYYY-MM-DD
    time = serializers.CharField()      # HH:MM
    tz = serializers.CharField(required=False, default="Europe/London")

    customerName = serializers.CharField(max_length=120)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=40)
    notes = serializers.CharField(required=False, allow_blank=True, default="")

    def validate_time(self, value: str):
        try:
            datetime.strptime(value, "%H:%M")
        except ValueError:
            raise serializers.ValidationError("time must be HH:MM")
        return value
class BookingRescheduleSerializer(serializers.Serializer):
    date = serializers.DateField()
    time = serializers.CharField()
    tz = serializers.CharField(required=False, default="Europe/London")

    def validate_time(self, value: str):
        try:
            datetime.strptime(value, "%H:%M")
        except ValueError:
            raise serializers.ValidationError("time must be HH:MM")
        return value
class AvailabilityQuerySerializer(serializers.Serializer):
    serviceId = serializers.IntegerField()
    from_date = serializers.DateField(source="from")
    to_date = serializers.DateField(source="to")
    tz = serializers.CharField(required=False, default="Europe/London")