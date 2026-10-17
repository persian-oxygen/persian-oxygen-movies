from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

from .models import User, AccountPreference


class ProfileForm(forms.ModelForm):

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user')

        super(ProfileForm, self).__init__(*args, **kwargs)

        self.fields['username'].help_text = None

        if not user.is_superuser:
            self.fields['username'].disabled = True
            self.fields['email'].disabled = True
            self.fields['special_user'].disabled = True
            self.fields['is_author'].disabled = True

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'first_name',
            'last_name',
            'special_user',
            'is_author'
        ]


class SignupForm(UserCreationForm):

    email = forms.EmailField(max_length=200)

    class Meta:
        model = User
        fields = (
            'username',
            'email',
            'password1',
            'password2'
        )


class ProfilePhotoUploadForm(forms.Form):
    image = forms.ImageField(
        label="Choose a Profile Photo",
        help_text="Supported image formats. Maximum file size: 5 MB.",
        widget=forms.ClearableFileInput(
            attrs={
                "accept": "image/jpeg,image/png,image/webp,image/gif",
                "class": "profile-photo-input",
            }
        ),
    )

    def clean_image(self):
        image = self.cleaned_data["image"]

        if image.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                "The image must be smaller than 5 MB."
            )

        allowed_formats = {"JPEG", "PNG", "WEBP", "GIF"}
        image_format = getattr(image.image, "format", None)

        if image_format not in allowed_formats:
            raise forms.ValidationError(
                "Please upload a JPEG, PNG, WEBP, or GIF image."
            )

        return image


# ============================================================
# EMAIL LOGIN FORM
# ============================================================

class EmailLoginForm(forms.Form):

    email = forms.EmailField(
        label='Email address',
        widget=forms.EmailInput(
            attrs={
                'autocomplete': 'email'
            }
        )
    )

    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(
            attrs={
                'autocomplete': 'current-password'
            }
        )
    )

    remember_me = forms.BooleanField(
        required=False
    )

    def __init__(self, request=None, *args, **kwargs):

        self.request = request
        self.user_cache = None

        super().__init__(*args, **kwargs)

    def clean(self):

        cleaned_data = super().clean()

        email = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if not email or not password:
            return cleaned_data

        try:
            user = User.objects.get(
                email__iexact=email
            )
        except User.DoesNotExist:
            user = None

        if user is None:

            raise ValidationError(
                'The email or password is incorrect.'
            )

        if not user.check_password(password):

            raise ValidationError(
                'The email or password is incorrect.'
            )

        if not user.is_active:

            raise ValidationError(
                'This account has not yet been activated.'
            )

        self.user_cache = user

        return cleaned_data

    def get_user(self):

        return self.user_cache


class AccountSettingsForm(forms.ModelForm):

    class Meta:
        model = AccountPreference
        fields = [
            'interface_language',
            'preferred_quality',
            'subtitle_language',
            'autoplay_trailers',
            'autoplay_next_episode',
        ]

        widgets = {
            'interface_language': forms.Select(
                attrs={'class': 'settings-select'}
            ),
            'preferred_quality': forms.Select(
                attrs={'class': 'settings-select'}
            ),
            'subtitle_language': forms.Select(
                attrs={'class': 'settings-select'}
            ),
            'autoplay_trailers': forms.CheckboxInput(
                attrs={'class': 'settings-checkbox'}
            ),
            'autoplay_next_episode': forms.CheckboxInput(
                attrs={'class': 'settings-checkbox'}
            ),
        }
