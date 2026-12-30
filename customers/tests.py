from datetime import date, time

from django.test import TestCase
from django.urls import reverse

from bookings.models import Booking
from customers.models import Customer
from services.models import Service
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


class CustomerDetailTests(TestCase):
    def setUp(self):
        Booking.objects.all().delete()
        Vehicle.objects.all().delete()
        Service.objects.all().delete()
        Customer.objects.all().delete()

        self.customer = Customer.objects.create(
            full_name='Aarav Sharma', phone='+1 555-0142', address='12 Maple Street'
        )
        self.other_customer = Customer.objects.create(
            full_name='Priya Nair', phone='+1 555-0198', address='48 Oak Avenue'
        )
        self.vehicle = Vehicle.objects.create(
            plate_number='ABC-1234', car_model='Toyota Camry',
            car_color='Silver', customer=self.customer,
        )
        self.other_vehicle = Vehicle.objects.create(
            plate_number='ZZZ-9999', car_model='Honda Civic',
            car_color='Red', customer=self.other_customer,
        )
        self.service = Service.objects.create(
            name='Basic Wash', description='Exterior wash', price=15.00
        )
        self.booking = Booking.objects.create(
            customer=self.customer, vehicle=self.vehicle, service=self.service,
            booking_date=date(2026, 12, 26), booking_time=time(10, 30),
            status=Booking.STATUS_COMPLETED,
        )
        self.other_booking = Booking.objects.create(
            customer=self.other_customer, vehicle=self.other_vehicle, service=self.service,
            booking_date=date(2026, 12, 27), booking_time=time(11, 0),
            status=Booking.STATUS_PENDING,
        )

    def test_detail_url_and_route_name(self):
        url = reverse('customers:detail', args=[self.customer.pk])
        self.assertEqual(url, f'/customers/{self.customer.pk}/')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'customers/customer_detail.html')

    def test_detail_shows_correct_customer_vehicles_and_bookings_only(self):
        response = self.client.get(reverse('customers:detail', args=[self.customer.pk]))
        self.assertContains(response, 'Aarav Sharma')
        self.assertContains(response, '+1 555-0142')
        self.assertContains(response, '12 Maple Street')
        self.assertContains(response, 'ABC-1234')
        self.assertContains(response, 'Toyota Camry')
        self.assertContains(response, 'Basic Wash')
        self.assertContains(response, '$15.00')
        # Other customer's records must never leak into this profile.
        self.assertNotContains(response, 'ZZZ-9999')
        self.assertNotContains(response, 'Honda Civic')
        self.assertEqual(list(response.context['vehicles']), [self.vehicle])
        self.assertEqual(response.context['bookings'], [self.booking])
        self.assertEqual(response.context['completed_total'], self.service.price)

        edit_url = reverse('customers:update', args=[self.customer.pk])
        delete_url = reverse('customers:delete', args=[self.customer.pk])
        self.assertContains(response, f'href="{edit_url}"')
        self.assertContains(response, f'href="{delete_url}"')
        self.assertContains(response, reverse('customers:list'))

    def test_detail_unknown_customer_returns_404(self):
        response = self.client.get(reverse('customers:detail', args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_customer_names_link_to_detail_on_list_dashboard_vehicles_and_bookings(self):
        detail_url = reverse('customers:detail', args=[self.customer.pk])
        for page in (
            reverse('customers:list'),
            reverse('dashboard'),
            reverse('vehicles:list'),
            reverse('bookings:list'),
        ):
            response = self.client.get(page)
            self.assertEqual(response.status_code, 200, page)
            self.assertContains(response, f'href="{detail_url}"', msg_prefix=page)
            # Clickable row target on customer directory rows.
            if page == reverse('customers:list'):
                self.assertContains(
                    response, f'data-href="{detail_url}"', msg_prefix=page
                )

    def test_dashboard_total_customers_card_links_to_customer_list(self):
        response = self.client.get(reverse('dashboard'))
        self.assertContains(response, f'href="{reverse("customers:list")}"')

    def test_edit_and_delete_flow_from_detail_links(self):
        # Edit link leads to a working update form that saves changes.
        edit_url = reverse('customers:update', args=[self.customer.pk])
        self.assertEqual(self.client.get(edit_url).status_code, 200)
        response = self.client.post(edit_url, {
            'full_name': 'Aarav S. Sharma',
            'phone': '+1 555-0188',
            'address': '99 New Road',
        })
        self.assertRedirects(response, reverse('customers:list'))
        self.customer.refresh_from_db()
        self.assertEqual(self.customer.full_name, 'Aarav S. Sharma')

        # Updated detail page reflects the edit and Cancel on delete returns to detail.
        detail_url = reverse('customers:detail', args=[self.customer.pk])
        self.assertContains(self.client.get(detail_url), 'Aarav S. Sharma')
        self.assertContains(self.client.get(reverse('customers:delete', args=[self.customer.pk])), detail_url)

        # Deleting cascades to the customer's vehicles/bookings, leaves others intact.
        response = self.client.post(reverse('customers:delete', args=[self.customer.pk]))
        self.assertRedirects(response, reverse('customers:list'))
        self.assertFalse(Customer.objects.filter(pk=self.customer.pk).exists())
        self.assertFalse(Vehicle.objects.filter(pk=self.vehicle.pk).exists())
        self.assertFalse(Booking.objects.filter(pk=self.booking.pk).exists())
        self.assertTrue(Customer.objects.filter(pk=self.other_customer.pk).exists())
        self.assertTrue(Vehicle.objects.filter(pk=self.other_vehicle.pk).exists())
        self.assertEqual(self.client.get(detail_url).status_code, 404)
