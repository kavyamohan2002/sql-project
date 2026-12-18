from django import forms
from django.core.validators import RegexValidator

from .models import Seat


class BookingForm(forms.Form):
    customer_name = forms.CharField(
        max_length=120,
        widget=forms.TextInput(
            attrs={"class": "form-control", "autocomplete": "name"}
        ),
    )
    customer_email = forms.EmailField(
        widget=forms.EmailInput(
            attrs={"class": "form-control", "autocomplete": "email"}
        )
    )
    customer_phone = forms.CharField(
        max_length=20,
        validators=[
            RegexValidator(
                regex=r"^\+?[0-9 ()-]{7,20}$",
                message="Enter a valid phone number.",
            )
        ],
        widget=forms.TextInput(
            attrs={"class": "form-control", "autocomplete": "tel"}
        ),
    )
    seats = forms.ModelMultipleChoiceField(
        queryset=Seat.objects.none(),
        required=True,
        error_messages={"required": "Select at least one available seat."},
    )

    def __init__(self, *args, show, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["seats"].queryset = show.seats.filter(
            status=Seat.Status.AVAILABLE, booking__isnull=True
        )

    def clean_customer_name(self):
        name = self.cleaned_data["customer_name"].strip()
        if not name:
            raise forms.ValidationError("Enter your name.")
        return name


class BookingLookupForm(forms.Form):
    booking_id = forms.UUIDField(
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    customer_email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )
