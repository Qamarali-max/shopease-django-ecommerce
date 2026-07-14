from django import forms
from .models import Order


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ("full_name", "email", "phone_number", "address_line",
                   "city", "state", "zip_code", "country", "payment_method")
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Full name"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "Email address"}),
            "phone_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "Phone number"}),
            "address_line": forms.TextInput(attrs={"class": "form-control", "placeholder": "Street address"}),
            "city": forms.TextInput(attrs={"class": "form-control", "placeholder": "City"}),
            "state": forms.TextInput(attrs={"class": "form-control", "placeholder": "State"}),
            "zip_code": forms.TextInput(attrs={"class": "form-control", "placeholder": "ZIP code"}),
            "country": forms.TextInput(attrs={"class": "form-control", "placeholder": "Country"}),
            "payment_method": forms.RadioSelect(),
        }
