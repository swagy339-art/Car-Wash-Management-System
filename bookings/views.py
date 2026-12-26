from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookingForm
from .models import Booking


def booking_list(request):
    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    bookings = Booking.objects.select_related('customer', 'vehicle', 'service').all()
    if query:
        bookings = bookings.filter(
            Q(customer__full_name__icontains=query)
            | Q(vehicle__plate_number__icontains=query)
            | Q(vehicle__car_model__icontains=query)
            | Q(service__name__icontains=query)
            | Q(status__icontains=query)
        )
    valid_statuses = [choice[0] for choice in Booking.STATUS_CHOICES]
    if status in valid_statuses:
        bookings = bookings.filter(status=status)
    return render(request, 'bookings/booking_list.html', {
        'bookings': bookings,
        'query': query,
        'status': status,
    })


def booking_create(request):
    form = BookingForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        booking = form.save()
        messages.success(request, f'Booking #{booking.pk} created.')
        return redirect('bookings:list')
    return render(request, 'bookings/booking_form.html', {
        'form': form,
        'title': 'New Booking',
    })


def booking_update(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    form = BookingForm(request.POST or None, instance=booking)
    if request.method == 'POST' and form.is_valid():
        booking = form.save()
        messages.success(request, f'Booking #{booking.pk} updated.')
        return redirect('bookings:list')
    return render(request, 'bookings/booking_form.html', {
        'form': form,
        'title': 'Edit Booking',
        'booking': booking,
    })


def booking_status_update(request, pk):
    """Quick status change from the bookings table."""
    if request.method == 'POST':
        booking = get_object_or_404(Booking, pk=pk)
        new_status = request.POST.get('status')
        valid_statuses = [choice[0] for choice in Booking.STATUS_CHOICES]
        if new_status in valid_statuses:
            booking.status = new_status
            booking.save()
            messages.success(request, f'Booking #{booking.pk} marked {new_status}.')
        else:
            messages.error(request, 'Invalid booking status.')
    return redirect('bookings:list')


def booking_delete(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == 'POST':
        booking_id = booking.pk
        booking.delete()
        messages.success(request, f'Booking #{booking_id} deleted.')
        return redirect('bookings:list')
    return render(request, 'bookings/booking_confirm_delete.html', {
        'booking': booking,
    })
