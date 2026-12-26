from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer', 'vehicle', 'service', 'booking_date', 'booking_time', 'total_price', 'status')
    list_filter = ('status', 'booking_date')
    search_fields = ('customer__full_name', 'vehicle__plate_number', 'service__name')
    readonly_fields = ('total_price',)
