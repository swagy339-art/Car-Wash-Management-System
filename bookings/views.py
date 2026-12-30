from datetime import date

from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import BookingForm
from .models import Booking


def booking_list(request):
    query = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip()
    raw_date = request.GET.get('date', '').strip()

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
    if status not in valid_statuses:
        status = ''
    else:
        bookings = bookings.filter(status=status)

    date_filter = ''
    if raw_date.lower() == 'today':
        date_filter = timezone.localdate().isoformat()
    elif raw_date:
        try:
            date_filter = date.fromisoformat(raw_date).isoformat()
        except ValueError:
            date_filter = ''
    if date_filter:
        bookings = bookings.filter(booking_date=date_filter)

    return render(request, 'bookings/booking_list.html', {
        'bookings': bookings,
        'query': query,
        'status': status,
        'date_filter': date_filter,
    })


def booking_create(request):
    initial = None
    if request.method == 'GET':
        now = timezone.localtime()
        initial = {
            'booking_date': now.date(),
            'booking_time': now.time().replace(second=0, microsecond=0),
        }
    form = BookingForm(request.POST or None, initial=initial)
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


def _safe_next_url(request):
    """Return the submitted 'next' URL only if it stays on this site."""
    next_url = request.POST.get('next', '')
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return None


def booking_status_update(request, pk):
    """Quick status change from the bookings table (preserves active filters)."""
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
    return redirect(_safe_next_url(request) or 'bookings:list')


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
