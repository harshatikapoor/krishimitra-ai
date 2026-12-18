from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from .models import Profile

User = get_user_model()

class ProfileForm(forms.ModelForm):
    name = forms.CharField(max_length=60, label="Your name")
    class Meta:
        model = Profile
        fields = ["country", "state", "district", "village", "language"]

class RegisterForm(ProfileForm):
    contact = forms.CharField(max_length=80, label="Mobile number or email")
    password1 = forms.CharField(widget=forms.PasswordInput, label="Password")
    password2 = forms.CharField(widget=forms.PasswordInput, label="Confirm password")
    field_order = ["name", "contact", "password1", "password2", "country", "state", "district", "village", "language"]

    def clean_contact(self):
        c = self.cleaned_data["contact"].strip().lower()
        if User.objects.filter(username=c).exists():
            raise forms.ValidationError("This mobile number or email is already registered.")
        return c

    def clean(self):
        data = super().clean()
        if data.get("password1") != data.get("password2"):
            self.add_error("password2", "Passwords do not match.")
        elif data.get("password1"):
            try:
                validate_password(data["password1"])
            except forms.ValidationError as e:
                self.add_error("password1", e)
        return data
