from django.shortcuts import render
from bookings.models import Booking
from customers.models import Customer
from services.models import Service
from vehicles.models import Vehicle


def dashboard(request):
    """Simple homepage with record counts and the most recent bookings."""
    context = {
        'total_customers': Customer.objects.count(),
        'total_vehicles': Vehicle.objects.count(),
        'total_services': Service.objects.count(),
        'total_bookings': Booking.objects.count(),
        'pending_bookings': Booking.objects.filter(status=Booking.STATUS_PENDING).count(),
        'recent_bookings': Booking.objects.select_related(
            'customer', 'vehicle', 'service'
        )[:6],
    }
    return render(request, 'dashboard.html', context)
