from django import forms

from .models import NewsletterSubscriber, Reservation


class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = [
            "full_name",
            "email_address",
            "phone_number",
            "number_of_guests",
            "date",
            "preferred_time",
            "special_request",
        ]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "preferred_time": forms.TimeInput(attrs={"type": "time"}),
            "number_of_guests": forms.NumberInput(attrs={"min": 1, "max": 50}),
            "special_request": forms.Textarea(attrs={"rows": 4}),
        }

    def clean_number_of_guests(self):
        n = self.cleaned_data["number_of_guests"]
        if n < 1:
            raise forms.ValidationError("Number of guests must be at least 1.")
        return n


class NewsletterForm(forms.ModelForm):
    class Meta:
        model = NewsletterSubscriber
        fields = ["email_address"]
        widgets = {
            "email_address": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
        }


class DummyPaymentForm(forms.Form):
    customer_name = forms.CharField(max_length=200, required=True)
    customer_email = forms.EmailField(required=True)

    card_number = forms.CharField(max_length=19, required=True, help_text="Use 4242 4242 4242 4242 for success.")
    expiry = forms.CharField(max_length=7, required=True, help_text="MM/YY")
    cvc = forms.CharField(max_length=4, required=True)

    def clean_card_number(self):
        raw = self.cleaned_data["card_number"]
        digits = "".join(ch for ch in raw if ch.isdigit())
        if len(digits) < 12:
            raise forms.ValidationError("Enter a valid card number.")
        return digits

    def clean_expiry(self):
        exp = self.cleaned_data["expiry"].strip()
        if "/" not in exp:
            raise forms.ValidationError("Use MM/YY.")
        mm, yy = exp.split("/", 1)
        mm = mm.strip()
        yy = yy.strip()
        if not (mm.isdigit() and yy.isdigit() and len(mm) == 2 and len(yy) == 2):
            raise forms.ValidationError("Use MM/YY.")
        m = int(mm)
        if m < 1 or m > 12:
            raise forms.ValidationError("Invalid month.")
        return f"{mm}/{yy}"

    def clean_cvc(self):
        cvc = "".join(ch for ch in self.cleaned_data["cvc"] if ch.isdigit())
        if len(cvc) not in (3, 4):
            raise forms.ValidationError("Enter a valid CVC.")
        return cvc
