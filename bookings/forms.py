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

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        pk = option_pk(value)
        if pk not in (None, ''):
            try:
                option['attrs']['data-customer'] = Vehicle.objects.get(pk=pk).customer_id
            except (Vehicle.DoesNotExist, ValueError, TypeError):
                pass
        return option


class ServiceSelect(forms.Select):
    """Adds data-price to each option so the form can preview the booking total."""

    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        pk = option_pk(value)
        if pk not in (None, ''):
            try:
                option['attrs']['data-price'] = str(Service.objects.get(pk=pk).price)
            except (Service.DoesNotExist, ValueError, TypeError):
                pass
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
            'booking_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }
