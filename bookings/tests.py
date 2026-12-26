"""Tests for models, relationships, forms, and all CRUD views."""

from datetime import date, time

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from bookings.forms import BookingForm
from bookings.models import Booking
from customers.models import Customer
from services.models import Service
from vehicles.models import Vehicle


class BaseCarWashTests(TestCase):
    """Clear the sample data migration so every test starts from a clean database."""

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
        self.second_vehicle = Vehicle.objects.create(
            plate_number='BMW-3310', car_model='BMW 330i',
            car_color='Black', customer=self.customer,
        )
        self.basic = Service.objects.create(
            name='Basic Wash', description='Exterior wash', price=15.00
        )
        self.premium = Service.objects.create(
            name='Premium Wash', description='Wash and wax', price=30.00
        )
        self.booking = Booking.objects.create(
            customer=self.customer, vehicle=self.vehicle, service=self.basic,
            booking_date=date(2026, 12, 26), booking_time=time(10, 30),
        )


class ModelRelationshipTests(BaseCarWashTests):
    def test_customer_owns_multiple_vehicles_and_bookings(self):
        self.assertEqual(self.customer.vehicles.count(), 2)
        self.assertEqual(self.customer.bookings.count(), 1)

    def test_vehicle_and_service_have_multiple_bookings(self):
        Booking.objects.create(
            customer=self.customer, vehicle=self.vehicle, service=self.premium,
            booking_date=date(2026, 12, 27), booking_time=time(11, 0),
        )
        self.assertEqual(self.vehicle.bookings.count(), 2)
        self.assertEqual(self.basic.bookings.count(), 1)
        self.assertEqual(self.premium.bookings.count(), 1)

    def test_total_price_is_set_from_service(self):
        self.assertEqual(self.booking.total_price, self.basic.price)

    def test_status_change_does_not_overwrite_total_price(self):
        self.basic.price = 25.00
        self.basic.save()
        self.booking.status = Booking.STATUS_COMPLETED
        self.booking.save()
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.total_price, 15.00)

    def test_changing_service_updates_total_price(self):
        self.booking.service = self.premium
        self.booking.save()
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.total_price, self.premium.price)

    def test_cascade_deletes(self):
        self.customer.delete()
        self.assertEqual(Vehicle.objects.count(), 0)
        self.assertEqual(Booking.objects.count(), 0)

        # Re-create records to check vehicle and service cascades too.
        vehicle = Vehicle.objects.create(
            plate_number='XYZ-7788', car_model='Honda CR-V',
            car_color='Blue', customer=self.other_customer,
        )
        Booking.objects.create(
            customer=self.other_customer, vehicle=vehicle, service=self.basic,
            booking_date=date(2026, 12, 28), booking_time=time(9, 0),
        )
        vehicle.delete()
        self.assertEqual(Booking.objects.count(), 0)

        Booking.objects.create(
            customer=self.other_customer,
            vehicle=Vehicle.objects.create(
                plate_number='EV-9042', car_model='Tesla Model 3',
                car_color='White', customer=self.other_customer,
            ),
            service=self.basic,
            booking_date=date(2026, 12, 29), booking_time=time(9, 0),
        )
        self.basic.delete()
        self.assertEqual(Booking.objects.count(), 0)

    def test_string_representations(self):
        self.assertEqual(str(self.customer), 'Aarav Sharma')
        self.assertEqual(str(self.vehicle), 'Toyota Camry (ABC-1234)')
        self.assertEqual(str(self.basic), 'Basic Wash')
        self.assertIn('Aarav Sharma', str(self.booking))


class BookingFormTests(BaseCarWashTests):
    def payload(self, **overrides):
        data = {
            'customer': self.customer.pk,
            'vehicle': self.vehicle.pk,
            'service': self.basic.pk,
            'booking_date': '2026-12-30',
            'booking_time': '14:00',
            'status': Booking.STATUS_PENDING,
        }
        data.update(overrides)
        return data

    def test_valid_booking_form(self):
        form = BookingForm(data=self.payload())
        self.assertTrue(form.is_valid(), form.errors)

    def test_rejects_vehicle_of_another_customer(self):
        other_vehicle = Vehicle.objects.create(
            plate_number='XYZ-7788', car_model='Honda CR-V',
            car_color='Blue', customer=self.other_customer,
        )
        form = BookingForm(data=self.payload(vehicle=other_vehicle.pk))
        self.assertFalse(form.is_valid())
        self.assertIn('vehicle', form.errors)

    def test_widget_option_attributes(self):
        html = str(BookingForm()['vehicle'])
        self.assertIn(f'data-customer="{self.customer.pk}"', html)
        service_html = str(BookingForm()['service'])
        self.assertIn('data-price="15.00"', service_html)


class DashboardViewTests(BaseCarWashTests):
    def test_dashboard_counts_and_recent_bookings(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_customers'], 2)
        self.assertEqual(response.context['total_vehicles'], 2)
        self.assertEqual(response.context['total_services'], 2)
        self.assertEqual(response.context['total_bookings'], 1)
        self.assertEqual(response.context['pending_bookings'], 1)
        self.assertContains(response, 'Recent Bookings')
        self.assertContains(response, 'Aarav Sharma')
        self.assertContains(response, reverse('bookings:update', args=[self.booking.pk]))


class CustomerCRUDTests(BaseCarWashTests):
    def test_list_and_search(self):
        self.assertContains(self.client.get(reverse('customers:list')), 'Aarav Sharma')
        response = self.client.get(reverse('customers:list'), {'q': 'Priya'})
        self.assertContains(response, 'Priya Nair')
        self.assertNotContains(response, 'Aarav Sharma')

    def test_create_update_delete(self):
        response = self.client.post(reverse('customers:create'), {
            'full_name': 'Daniel Brooks', 'phone': '555-0115', 'address': '7 Pine Road',
        })
        self.assertRedirects(response, reverse('customers:list'))
        customer = Customer.objects.get(full_name='Daniel Brooks')

        response = self.client.post(reverse('customers:update', args=[customer.pk]), {
            'full_name': 'Daniel B.', 'phone': '555-0116', 'address': '8 Pine Road',
        })
        self.assertRedirects(response, reverse('customers:list'))
        customer.refresh_from_db()
        self.assertEqual(customer.full_name, 'Daniel B.')

        self.assertEqual(
            self.client.get(reverse('customers:delete', args=[customer.pk])).status_code, 200
        )
        self.assertRedirects(
            self.client.post(reverse('customers:delete', args=[customer.pk])),
            reverse('customers:list'),
        )
        self.assertFalse(Customer.objects.filter(pk=customer.pk).exists())

    def test_required_fields_validated(self):
        response = self.client.post(reverse('customers:create'), {'full_name': ''})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Customer.objects.filter(full_name='').exists())


class VehicleCRUDTests(BaseCarWashTests):
    def test_list_and_search(self):
        self.assertContains(self.client.get(reverse('vehicles:list')), 'ABC-1234')
        response = self.client.get(reverse('vehicles:list'), {'q': 'BMW'})
        self.assertContains(response, 'BMW-3310')
        self.assertNotContains(response, 'ABC-1234')

    def test_create_update_delete(self):
        response = self.client.post(reverse('vehicles:create'), {
            'plate_number': 'MST-5021', 'car_model': 'Ford Mustang',
            'car_color': 'Red', 'customer': self.other_customer.pk,
        })
        self.assertRedirects(response, reverse('vehicles:list'))
        vehicle = Vehicle.objects.get(plate_number='MST-5021')

        response = self.client.post(reverse('vehicles:update', args=[vehicle.pk]), {
            'plate_number': 'MST-9999', 'car_model': 'Ford Mustang GT',
            'car_color': 'Blue', 'customer': self.other_customer.pk,
        })
        self.assertRedirects(response, reverse('vehicles:list'))
        vehicle.refresh_from_db()
        self.assertEqual(vehicle.plate_number, 'MST-9999')

        self.assertEqual(
            self.client.get(reverse('vehicles:delete', args=[vehicle.pk])).status_code, 200
        )
        self.assertRedirects(
            self.client.post(reverse('vehicles:delete', args=[vehicle.pk])),
            reverse('vehicles:list'),
        )
        self.assertFalse(Vehicle.objects.filter(pk=vehicle.pk).exists())

    def test_duplicate_plate_rejected(self):
        response = self.client.post(reverse('vehicles:create'), {
            'plate_number': 'ABC-1234', 'car_model': 'Another Car',
            'car_color': 'Red', 'customer': self.customer.pk,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Vehicle.objects.filter(plate_number='ABC-1234').count(), 1)


class ServiceCRUDTests(BaseCarWashTests):
    def test_list_and_search(self):
        self.assertContains(self.client.get(reverse('services:list')), 'Basic Wash')
        response = self.client.get(reverse('services:list'), {'q': 'Premium'})
        self.assertContains(response, 'Premium Wash')
        self.assertNotContains(response, 'Basic Wash')

    def test_create_update_delete(self):
        response = self.client.post(reverse('services:create'), {
            'name': 'Interior Cleaning', 'description': 'Vacuum and wipe', 'price': '25.00',
        })
        self.assertRedirects(response, reverse('services:list'))
        service = Service.objects.get(name='Interior Cleaning')

        response = self.client.post(reverse('services:update', args=[service.pk]), {
            'name': 'Deep Interior', 'description': 'Full detail', 'price': '35.00',
        })
        self.assertRedirects(response, reverse('services:list'))
        service.refresh_from_db()
        self.assertEqual(service.price, 35.00)

        self.assertEqual(
            self.client.get(reverse('services:delete', args=[service.pk])).status_code, 200
        )
        self.assertRedirects(
            self.client.post(reverse('services:delete', args=[service.pk])),
            reverse('services:list'),
        )
        self.assertFalse(Service.objects.filter(pk=service.pk).exists())


class BookingCRUDTests(BaseCarWashTests):
    def test_list_search_and_status_filter(self):
        self.assertContains(self.client.get(reverse('bookings:list')), 'Aarav Sharma')
        response = self.client.get(reverse('bookings:list'), {'q': 'ABC-1234'})
        self.assertContains(response, 'ABC-1234')
        response = self.client.get(reverse('bookings:list'), {'status': 'Completed'})
        self.assertNotContains(response, 'Aarav Sharma')
        response = self.client.get(reverse('bookings:list'), {'status': 'Pending'})
        self.assertContains(response, 'Aarav Sharma')

    def test_create_update_delete(self):
        response = self.client.post(reverse('bookings:create'), {
            'customer': self.other_customer.pk, 'vehicle': self.second_vehicle.pk,
            'service': self.premium.pk, 'booking_date': '2026-12-30',
            'booking_time': '15:00', 'status': Booking.STATUS_PENDING,
        })
        # second_vehicle belongs to self.customer, not other_customer.
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Booking.objects.count(), 1)

        other_vehicle = Vehicle.objects.create(
            plate_number='XYZ-7788', car_model='Honda CR-V',
            car_color='Blue', customer=self.other_customer,
        )
        response = self.client.post(reverse('bookings:create'), {
            'customer': self.other_customer.pk, 'vehicle': other_vehicle.pk,
            'service': self.premium.pk, 'booking_date': '2026-12-30',
            'booking_time': '15:00', 'status': Booking.STATUS_PENDING,
        })
        self.assertRedirects(response, reverse('bookings:list'))
        booking = Booking.objects.get(vehicle=other_vehicle)
        self.assertEqual(booking.total_price, self.premium.price)

        response = self.client.post(reverse('bookings:update', args=[booking.pk]), {
            'customer': self.other_customer.pk, 'vehicle': other_vehicle.pk,
            'service': self.basic.pk, 'booking_date': '2026-12-31',
            'booking_time': '16:00', 'status': Booking.STATUS_COMPLETED,
        })
        self.assertRedirects(response, reverse('bookings:list'))
        booking.refresh_from_db()
        self.assertEqual(booking.total_price, self.basic.price)
        self.assertEqual(booking.status, Booking.STATUS_COMPLETED)

        self.assertEqual(
            self.client.get(reverse('bookings:delete', args=[booking.pk])).status_code, 200
        )
        self.assertRedirects(
            self.client.post(reverse('bookings:delete', args=[booking.pk])),
            reverse('bookings:list'),
        )
        self.assertFalse(Booking.objects.filter(pk=booking.pk).exists())

    def test_quick_status_update_and_invalid_status(self):
        response = self.client.post(
            reverse('bookings:status', args=[self.booking.pk]),
            {'status': Booking.STATUS_COMPLETED},
        )
        self.assertRedirects(response, reverse('bookings:list'))
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.STATUS_COMPLETED)

        response = self.client.post(
            reverse('bookings:status', args=[self.booking.pk]),
            {'status': 'NotAStatus'},
        )
        self.assertRedirects(response, reverse('bookings:list'))
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, Booking.STATUS_COMPLETED)


class NavigationTests(BaseCarWashTests):
    """Every link rendered on a page should point to a working route."""

    def test_all_internal_links_return_200(self):
        admin_user = User.objects.create_superuser('admin', 'admin@example.com', 'pass12345')
        self.client.force_login(admin_user)

        pages = [
            reverse('dashboard'),
            reverse('customers:list'),
            reverse('vehicles:list'),
            reverse('services:list'),
            reverse('bookings:list'),
        ]
        from html.parser import HTMLParser

        class LinkParser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.urls = []

            def handle_starttag(self, tag, attrs):
                if tag == 'a':
                    for key, value in attrs:
                        if key == 'href' and value:
                            self.urls.append(value)

        for page in pages:
            response = self.client.get(page)
            self.assertEqual(response.status_code, 200)
            parser = LinkParser()
            parser.feed(response.content.decode())
            for url in parser.urls:
                self.assertFalse(url.startswith('#'), f'Placeholder link on {page}: {url}')
                if url.startswith('/'):
                    target = self.client.get(url)
                    self.assertEqual(target.status_code, 200, f'Broken link {url} on {page}')
