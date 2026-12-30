from decimal import Decimal

from django import forms
from .models import Service


class ServiceForm(forms.ModelForm):
    price = forms.DecimalField(
        label='Price',
        min_value=Decimal('0'),
        max_digits=10,
        decimal_places=2,
        error_messages={
            'min_value': 'Price cannot be negative.',
            'max_digits': 'Price is too large.',
            'max_decimal_places': 'Price can have at most 2 decimal places.',
        },
        widget=forms.NumberInput(attrs={
            'class': 'form-control', 'min': '0', 'step': '0.01',
            'placeholder': '0.00',
        }),
    )

    class Meta:
        model = Service
        fields = ['name', 'description', 'price']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. Basic Wash',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'What is included in this service?',
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '0', 'step': '0.01',
                'placeholder': '0.00',
            }),
        }
