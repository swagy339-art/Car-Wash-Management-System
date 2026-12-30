from django.db.models import Count
from django.shortcuts import render
from django.utils import timezone
from bookings.models import Booking
from customers.models import Customer
from services.models import Service
from vehicles.models import Vehicle


def dashboard(request):
    """Simple homepage with record counts and the most recent bookings."""
    return render(request, 'dashboard.html', {
        'total_customers': Customer.objects.count(),
        'total_vehicles': Vehicle.objects.count(),
        'total_services': Service.objects.count(),
        'total_bookings': Booking.objects.count(),
        'pending_bookings': Booking.objects.filter(status=Booking.STATUS_PENDING).count(),
        'completed_bookings': Booking.objects.filter(status=Booking.STATUS_COMPLETED).count(),
        'cancelled_bookings': Booking.objects.filter(status=Booking.STATUS_CANCELLED).count(),
        'today_bookings': Booking.objects.filter(booking_date=timezone.localdate()).count(),
        'recent_bookings': Booking.objects.select_related(
            'customer', 'vehicle', 'service'
        )[:6],
        'customers': Customer.objects.annotate(vehicle_count=Count('vehicles'))[:12],
    })
