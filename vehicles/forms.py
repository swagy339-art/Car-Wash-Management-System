from django import forms
from .models import Vehicle


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ['plate_number', 'car_model', 'car_color', 'customer']
        widgets = {
            'plate_number': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. ABC-1234',
            }),
            'car_model': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. Toyota Camry',
            }),
            'car_color': forms.TextInput(attrs={
                'class': 'form-control', 'placeholder': 'e.g. Silver',
            }),
            'customer': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_plate_number(self):
        # Normalize plate numbers to uppercase so 'abc-1234' and 'ABC-1234' are treated the same.
        return self.cleaned_data['plate_number'].strip().upper()
