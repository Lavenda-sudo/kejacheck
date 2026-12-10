from django import forms
from django.contrib.auth.models import User
from .models import Building, TenantReview, BuildingQuestion, BuildingAnswer, ContactMessage
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordResetForm, SetPasswordForm
RATING_CHOICES = [
    (5, '5 - Excellent'),
    (4, '4 - Good'),
    (3, '3 - Average'),
    (2, '2 - Poor'),
    (1, '1 - Terrible'),
]


class BuildingForm(forms.ModelForm):
    class Meta:
        model = Building
        fields = ['name', 'area', 'landmark', 'house_type', 'water_source', 'typical_rent', 'photo']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Greenview Apartments'}),
            'area': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Roysambu, Rongai, Kilimani'}),
            'landmark': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Opposite Quickmart'}),
            'house_type': forms.Select(attrs={'class': 'form-select'}),
            'water_source': forms.Select(attrs={'class': 'form-select'}),
            'typical_rent': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 15000'}),
            'photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class TenantReviewForm(forms.ModelForm):
    class Meta:
        model = TenantReview
        fields = [
            'stay_year',
            'water_rating', 'security_rating', 'noise_rating', 'deposit_rating',
            'actual_monthly_cost',
            'flag_water_shortage', 'flag_hidden_fees', 'flag_deposit_issues',
            'flag_viewing_scam', 'flag_bad_wifi',
            'pros', 'cons',
        ]
        widgets = {
            'stay_year': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 2024 - Present'}),
            'water_rating': forms.Select(choices=RATING_CHOICES, attrs={'class': 'form-select'}),
            'security_rating': forms.Select(choices=RATING_CHOICES, attrs={'class': 'form-select'}),
            'noise_rating': forms.Select(choices=RATING_CHOICES, attrs={'class': 'form-select'}),
            'deposit_rating': forms.Select(choices=RATING_CHOICES, attrs={'class': 'form-select'}),
            'actual_monthly_cost': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Total rent + bills in KES'}),
            'flag_water_shortage': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'flag_hidden_fees': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'flag_deposit_issues': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'flag_viewing_scam': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'flag_bad_wifi': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'pros': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'What did you like about living here?'}),
            'cons': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'What warnings should new tenants know?'}),
        }


class QuestionForm(forms.ModelForm):
    class Meta:
        model = BuildingQuestion
        fields = ['question_text']
        widgets = {
            'question_text': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ask a question (e.g., Does Safaricom Fibre reach here?)'
            })
        }


class AnswerForm(forms.ModelForm):
    class Meta:
        model = BuildingAnswer
        fields = ['answer_text']
        widgets = {
            'answer_text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Share what you know...'
            })
        }

class SignUpForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'you@example.com'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Choose a username (no spaces)'
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Create a password (min. 8 characters)'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm your password'
        })
        for field in self.fields.values():
            field.help_text = None

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class CustomPasswordResetForm(PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your registered email'
        })


class CustomSetPasswordForm(SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['new_password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'New password (min. 8 characters)'
        })
        self.fields['new_password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Confirm new password'
        })
        for field in self.fields.values():
            field.help_text = None


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your username'
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Enter your password'
        })

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your full name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'you@example.com'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Report a fake review / Partnership'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Write your message here...'}),
        }