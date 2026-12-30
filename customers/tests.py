from django.test import TestCase
from django.urls import reverse

from bookings.models import Booking
from customers.models import Customer
from vehicles.models import Vehicle

from .forms import CustomerForm


class CustomerValidationTests(TestCase):
    def setUp(self):
        Booking.objects.all().delete()
        Vehicle.objects.all().delete()
        Customer.objects.all().delete()

    def payload(self, phone):
        return {'full_name': 'Test Customer', 'phone': phone, 'address': '10 Main St'}

    def test_phone_validation_rejects_letters_and_bad_symbols(self):
        for bad in ('abc!!', '123', '12/34/5678', '++1 555 0142'):
            form = CustomerForm(data=self.payload(bad))
            self.assertFalse(form.is_valid(), f'Should reject phone {bad!r}')
            self.assertIn('phone', form.errors)

    def test_phone_validation_accepts_common_formats(self):
        for good in ('+1 555-0142', '555-0115', '(020) 7946-0958', ' 555 0199 '):
            form = CustomerForm(data=self.payload(good))
            self.assertTrue(form.is_valid(), f'Should accept phone {good!r}: {form.errors}')

    def test_customer_create_view_with_bad_phone_shows_errors(self):
        response = self.client.post(reverse('customers:create'), self.payload('abc!!'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Customer.objects.count(), 0)
        self.assertContains(response, 'field-invalid')
        self.assertContains(response, 'errorlist')

    def test_customer_list_uses_vehicle_count_annotation(self):
        customer = Customer.objects.create(full_name='Fleet Owner', phone='555-0199')
        Vehicle.objects.create(
            plate_number='FLT-001', car_model='Van', car_color='White', customer=customer,
        )
        Vehicle.objects.create(
            plate_number='FLT-002', car_model='Truck', car_color='Blue', customer=customer,
        )
        response = self.client.get(reverse('customers:list'))
        self.assertEqual(response.status_code, 200)
        listed = [c for c in response.context['customers'] if c.pk == customer.pk]
        self.assertEqual(len(listed), 1)
        self.assertEqual(listed[0].vehicle_count, 2)
