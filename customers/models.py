from django.db import models


class Customer(models.Model):
    """A car wash customer. One customer can own many vehicles and bookings."""

    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['full_name']

    def __str__(self):
        return self.full_name
