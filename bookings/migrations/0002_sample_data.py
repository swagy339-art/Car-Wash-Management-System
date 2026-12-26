"""Seed sample data for testing the Car Wash Management System."""

from datetime import date, time, timedelta

from django.db import migrations


def create_sample_data(apps, schema_editor):
    Customer = apps.get_model('customers', 'Customer')
    Vehicle = apps.get_model('vehicles', 'Vehicle')
    Service = apps.get_model('services', 'Service')
    Booking = apps.get_model('bookings', 'Booking')

    # Only seed once, so user edits are never overwritten.
    if Customer.objects.exists() or Service.objects.exists():
        return

    services = Service.objects.bulk_create([
        Service(name='Basic Wash', description='Exterior hand wash, wheel cleaning and dry.', price=15.00),
        Service(name='Premium Wash', description='Exterior wash, tire shine and protective wax.', price=30.00),
        Service(name='Interior Cleaning', description='Vacuum, dashboard wipe and window cleaning.', price=25.00),
        Service(name='Full Cleaning', description='Complete exterior wash and deep interior cleaning.', price=45.00),
    ])
    basic, premium, interior, full = services

    customers = Customer.objects.bulk_create([
        Customer(full_name='Aarav Sharma', phone='+1 555-0142', address='12 Maple Street, Springfield'),
        Customer(full_name='Priya Nair', phone='+1 555-0198', address='48 Oak Avenue, Springfield'),
        Customer(full_name='Daniel Brooks', phone='+1 555-0115', address='7 Pine Road, Greenville'),
        Customer(full_name='Mia Chen', phone='+1 555-0163', address='25 Lake Drive, Greenville'),
    ])
    aarav, priya, daniel, mia = customers

    vehicles = Vehicle.objects.bulk_create([
        Vehicle(plate_number='ABC-1234', car_model='Toyota Camry', car_color='Silver', customer=aarav),
        Vehicle(plate_number='XYZ-7788', car_model='Honda CR-V', car_color='Blue', customer=priya),
        Vehicle(plate_number='MST-5021', car_model='Ford Mustang', car_color='Red', customer=daniel),
        Vehicle(plate_number='EV-9042', car_model='Tesla Model 3', car_color='White', customer=mia),
        Vehicle(plate_number='BMW-3310', car_model='BMW 330i', car_color='Black', customer=aarav),
    ])
    camry, crv, mustang, tesla, bmw = vehicles

    today = date.today()
    Booking.objects.bulk_create([
        Booking(customer=aarav, vehicle=camry, service=full,
                booking_date=today + timedelta(days=1), booking_time=time(9, 30),
                total_price=full.price, status='Pending'),
        Booking(customer=priya, vehicle=crv, service=premium,
                booking_date=today + timedelta(days=1), booking_time=time(11, 0),
                total_price=premium.price, status='Pending'),
        Booking(customer=daniel, vehicle=mustang, service=basic,
                booking_date=today, booking_time=time(14, 0),
                total_price=basic.price, status='Pending'),
        Booking(customer=mia, vehicle=tesla, service=interior,
                booking_date=today - timedelta(days=1), booking_time=time(10, 0),
                total_price=interior.price, status='Completed'),
        Booking(customer=aarav, vehicle=bmw, service=premium,
                booking_date=today - timedelta(days=2), booking_time=time(13, 30),
                total_price=premium.price, status='Completed'),
        Booking(customer=priya, vehicle=crv, service=full,
                booking_date=today - timedelta(days=3), booking_time=time(8, 45),
                total_price=full.price, status='Cancelled'),
    ])


class Migration(migrations.Migration):
    dependencies = [
        ('customers', '0001_initial'),
        ('vehicles', '0001_initial'),
        ('services', '0001_initial'),
        ('bookings', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_sample_data, migrations.RunPython.noop),
    ]
