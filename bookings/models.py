from django.db import models
from customers.models import Customer
from vehicles.models import Vehicle
from services.models import Service


class Booking(models.Model):
    """A car wash appointment for a customer's vehicle."""

    STATUS_PENDING = 'Pending'
    STATUS_COMPLETED = 'Completed'
    STATUS_CANCELLED = 'Cancelled'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_COMPLETED, 'Completed'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='bookings',
    )
    booking_date = models.DateField()
    booking_time = models.TimeField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-booking_date', '-booking_time', '-id']

    def save(self, *args, **kwargs):
        # Set the price when a booking is created or its service changes.
        # Status changes and later price edits must not rewrite past totals.
        if self.pk:
            old_service_id = (
                type(self).objects.filter(pk=self.pk)
                .values_list('service_id', flat=True).first()
            )
            if old_service_id is None or old_service_id != self.service_id:
                self.total_price = self.service.price
        else:
            self.total_price = self.service.price
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.customer} - {self.vehicle} ({self.booking_date})'
