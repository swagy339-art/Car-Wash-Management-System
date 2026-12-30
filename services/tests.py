from django.test import TestCase
from django.urls import reverse

from bookings.models import Booking
from customers.models import Customer
from vehicles.models import Vehicle

from .forms import ServiceForm
from .models import Service


class ServiceValidationTests(TestCase):
    def setUp(self):
        Booking.objects.all().delete()
        Vehicle.objects.all().delete()
        Customer.objects.all().delete()
        Service.objects.all().delete()

    def test_negative_price_rejected_on_form(self):
        form = ServiceForm(data={'name': 'Negative Wash', 'description': '', 'price': '-25'})
        self.assertFalse(form.is_valid())
        self.assertIn('price', form.errors)
        self.assertIn('negative', str(form.errors['price']).lower())

    def test_zero_and_positive_price_accepted(self):
        self.assertTrue(ServiceForm(data={
            'name': 'Free Rinse', 'description': '', 'price': '0',
        }).is_valid())
        self.assertTrue(ServiceForm(data={
            'name': 'Deluxe Wax', 'description': '', 'price': '25.50',
        }).is_valid())

    def test_negative_price_rejected_via_view(self):
        response = self.client.post(reverse('services:create'), {
            'name': 'Invalid Wash', 'description': 'Should not save', 'price': '-5',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Service.objects.filter(name='Invalid Wash').exists())
        self.assertContains(response, 'field-invalid')
        self.assertContains(response, 'errorlist')
