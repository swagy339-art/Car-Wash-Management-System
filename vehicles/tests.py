from django.test import TestCase
from django.urls import reverse

from bookings.models import Booking
from customers.models import Customer
from vehicles.models import Vehicle


class VehicleValidationTests(TestCase):
    def setUp(self):
        Booking.objects.all().delete()
        Vehicle.objects.all().delete()
        Customer.objects.all().delete()
        self.customer = Customer.objects.create(full_name='Owner One', phone='555-0100')
        self.existing = Vehicle.objects.create(
            plate_number='ABC-1234', car_model='Sedan', car_color='Grey', customer=self.customer,
        )

    def test_plate_number_normalized_to_uppercase(self):
        response = self.client.post(reverse('vehicles:create'), {
            'plate_number': '  xyz-9abc  ', 'car_model': 'Hatchback',
            'car_color': 'Blue', 'customer': self.customer.pk,
        })
        self.assertRedirects(response, reverse('vehicles:list'))
        self.assertTrue(Vehicle.objects.filter(plate_number='XYZ-9ABC').exists())

    def test_lowercase_duplicate_plate_rejected(self):
        response = self.client.post(reverse('vehicles:create'), {
            'plate_number': 'abc-1234', 'car_model': 'Another Car',
            'car_color': 'Red', 'customer': self.customer.pk,
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'field-invalid')
        self.assertEqual(Vehicle.objects.filter(plate_number='ABC-1234').count(), 1)
        self.assertEqual(Vehicle.objects.count(), 1)
