import re

from django import forms
from .models import Customer

PHONE_ALLOWED_RE = re.compile(r'^\+?[0-9\s().-]+$')


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['full_name', 'phone', 'address']
        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. Aarav Sharma',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. +1 555-0142',
                'inputmode': 'tel',
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3, 'placeholder': 'Street, city...',
            }),
        }

    def clean_phone(self):
        phone = self.cleaned_data['phone'].strip()
        if not PHONE_ALLOWED_RE.fullmatch(phone):
            raise forms.ValidationError(
                'Enter a valid phone number using only digits, spaces, +, - or parentheses.'
            )
        digits = re.sub(r'\D', '', phone)
        if not 7 <= len(digits) <= 15:
            raise forms.ValidationError('Phone number must contain between 7 and 15 digits.')
        return phone
