
from django import forms
from .models import Booking, Review
from django.utils import timezone


class BookingForm(forms.ModelForm):

    class Meta:
        model = Booking

        fields = [
            'booking_date',
            'booking_time',
            'address',
            'phone',
            'notes',
        ]

        widgets = {
            'booking_date': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control'}
            ),

            'booking_time': forms.TimeInput(
                attrs={'type': 'time', 'class': 'form-control'}
            ),

            'address': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3}
            ),

            'phone': forms.TextInput(
                attrs={'class': 'form-control'}
            ),

            'notes': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3}
            ),
        }


    def clean_booking_date(self):
        booking_date = self.cleaned_data.get('booking_date')

        if booking_date and booking_date < timezone.localdate():
            raise forms.ValidationError(
                "You cannot book a service for a past date."
            )

        return booking_date

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')

        if phone and not phone.isdigit():
            raise forms.ValidationError(
                "Phone number must contain digits only."
            )

        if phone and len(phone) < 10:
            raise forms.ValidationError(
                "Please enter a valid phone number."
            )

        return phone

    def clean_address(self):
        address = self.cleaned_data.get('address')

        if address and len(address.strip()) < 5:
            raise forms.ValidationError(
                "Please enter a complete address."
            )

        return address



class ReviewForm(forms.ModelForm):

    class Meta:
        model = Review
        fields = ['rating', 'comment']

        widgets = {
            'rating': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'comment': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Write your experience...'
                }
            ),
        }