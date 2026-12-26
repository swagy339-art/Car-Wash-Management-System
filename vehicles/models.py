from django.db import models
from customers.models import Customer


class Vehicle(models.Model):
    """A vehicle registered under a customer. One vehicle can have many bookings."""

    plate_number = models.CharField(max_length=20, unique=True)
    car_model = models.CharField(max_length=100)
    car_color = models.CharField(max_length=50)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='vehicles',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['car_model']

    def __str__(self):
        return f'{self.car_model} ({self.plate_number})'
