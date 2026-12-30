from django import forms
from django.forms.models import ModelChoiceIteratorValue
from services.models import Service
from vehicles.models import Vehicle

from .models import Booking


def option_pk(value):
    """ModelChoiceField passes a ModelChoiceIteratorValue, not a plain pk."""
    return value.value if isinstance(value, ModelChoiceIteratorValue) else value


class VehicleSelect(forms.Select):
    """Adds data-customer to each option so the form can filter vehicles by customer."""

    def __init__(self, *args, customer_map=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.customer_map = customer_map or {}

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        pk = option_pk(value)
        if pk in self.customer_map:
            option['attrs']['data-customer'] = self.customer_map[pk]
        return option


class ServiceSelect(forms.Select):
    """Adds data-price to each option so the form can preview the booking total."""

    def __init__(self, *args, price_map=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.price_map = price_map or {}

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        pk = option_pk(value)
        if pk in self.price_map:
            option['attrs']['data-price'] = self.price_map[pk]
        return option


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['customer', 'vehicle', 'service', 'booking_date', 'booking_time', 'status']
        widgets = {
            'customer': forms.Select(attrs={'class': 'form-select', 'id': 'id_customer'}),
            'vehicle': VehicleSelect(attrs={'class': 'form-select', 'id': 'id_vehicle'}),
            'service': ServiceSelect(attrs={'class': 'form-select', 'id': 'id_service'}),
            'booking_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'booking_time': forms.TimeInput(
                format='%H:%M',
                attrs={'class': 'form-control', 'type': 'time'},
            ),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Two small queries instead of one query per dropdown option.
        self.fields['vehicle'].widget.customer_map = dict(
            Vehicle.objects.values_list('pk', 'customer_id')
        )
        self.fields['service'].widget.price_map = {
            pk: str(price) for pk, price in Service.objects.values_list('pk', 'price')
        }

    def clean(self):
        """Server-side check that the chosen vehicle belongs to the chosen customer."""
        cleaned_data = super().clean()
        customer = cleaned_data.get('customer')
        vehicle = cleaned_data.get('vehicle')
        if customer and vehicle and vehicle.customer_id != customer.pk:
            self.add_error(
                'vehicle',
                'This vehicle does not belong to the selected customer.',
            )
        return cleaned_data
