
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from .models import User


from django.contrib.auth import get_user_model



class UserRegistrationForm(UserCreationForm):
    full_name = forms.CharField(
        max_length=150,
        required=True,
        label="Full Name"
    )

    class Meta:
        model = User
        fields = ("username", "email")

    def save(self, commit=True):
        user = super().save(commit=False)

        full_name = self.cleaned_data["full_name"].strip()
        name_parts = full_name.split(maxsplit=1)

        user.first_name = name_parts[0]
        user.last_name = name_parts[1] if len(name_parts) > 1 else ""

        if commit:
            user.save()

        return user
    
    

class UserRegistrationForm(UserCreationForm):
    full_name = forms.CharField(
        max_length=150,
        required=True,
        label="Full Name"
    )

    class Meta:
        model = User
        fields = ("username", "email")

    def save(self, commit=True):
        user = super().save(commit=False)

        full_name = self.cleaned_data["full_name"].strip()
        name_parts = full_name.split(maxsplit=1)

        user.first_name = name_parts[0]
        user.last_name = name_parts[1] if len(name_parts) > 1 else ""

        if commit:
            user.save()

        return user


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Email or Username",
        widget=forms.TextInput(attrs={
            "placeholder": "Enter your email or username"
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "placeholder": "Enter your password"
        })
    )



User = get_user_model()


class ProfileUpdateForm(forms.ModelForm):
    full_name = forms.CharField(
        max_length=150,
        required=True,
        label="Full Name"
    )

    class Meta:
        model = User
        fields = ["email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance:
            self.fields["full_name"].initial = (
                f"{self.instance.first_name} "
                f"{self.instance.last_name}"
            ).strip()

    def save(self, commit=True):
        user = super().save(commit=False)

        full_name = self.cleaned_data["full_name"].strip()
        name_parts = full_name.split(maxsplit=1)

        user.first_name = name_parts[0]
        user.last_name = name_parts[1] if len(name_parts) > 1 else ""

        if commit:
            user.save()

        return user

