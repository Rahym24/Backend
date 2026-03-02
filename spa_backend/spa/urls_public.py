from django.urls import path
from .views_public import ServiceListView
from .views_availability import AvailabilityView
from .views_bookings import (
    BookingCreateHoldView,
    BookingDetailView,
    confirm_booking,
    cancel_booking,
    reschedule_booking,
)

urlpatterns = [
    path("services", ServiceListView.as_view(), name="spa_services_list"),
    path("bookings", BookingCreateHoldView.as_view(), name="spa_booking_create_hold"),
    path("bookings/<int:pk>", BookingDetailView.as_view(), name="spa_booking_detail"),
    path("bookings/<int:booking_id>/confirm", confirm_booking, name="spa_booking_confirm"),
    path("bookings/<int:booking_id>/cancel", cancel_booking, name="spa_booking_cancel"),
    path("bookings/<int:booking_id>/reschedule", reschedule_booking, name="spa_booking_reschedule"),
    path("availability", AvailabilityView.as_view(), name="spa_availability"),
]