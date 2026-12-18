
from django import forms
from django.contrib.auth.models import User
from .models import (
    CustomerProfile,
    ProviderProfile,
    ProviderAvailability
)


class CustomerRegistrationForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(
        widget=forms.PasswordInput
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput
    )

    class Meta:
        model = CustomerProfile
        fields = ['phone', 'address', 'profile_image']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")

        return cleaned_data


class ProviderRegistrationForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    email = forms.EmailField()
    password = forms.CharField(
        widget=forms.PasswordInput
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput
    )

class ProviderProfileUpdateForm(forms.ModelForm):

    class Meta:
        model = ProviderProfile
        fields = [
            'phone',
            'address',
            'experience',
            'description',
            'profile_image'
        ]

        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'form-control'
            }),

            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),

            'experience': forms.NumberInput(attrs={
                'class': 'form-control'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4
            }),

            'profile_image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
        }

    class Meta:
        model = ProviderProfile
        fields = [
            'phone',
            'address',
            'experience',
            'description',
            'profile_image'
        ]

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")

        return cleaned_data



from .models import ProviderAvailability


class ProviderAvailabilityForm(forms.ModelForm):

    class Meta:
        model = ProviderAvailability
        fields = [
            'day',
            'start_time',
            'end_time',
            'is_available'
        ]

        widgets = {
            'day': forms.Select(attrs={
                'class': 'form-control'
            }),

            'start_time': forms.TimeInput(attrs={
                'type': 'time',
                'class': 'form-control'
            }),

            'end_time': forms.TimeInput(attrs={
                'type': 'time',
                'class': 'form-control'
            }),

            'is_available': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
