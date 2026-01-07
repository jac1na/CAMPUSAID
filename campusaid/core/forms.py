# core/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.password_validation import password_validators_help_text_html
from core.models import CustomUser, Skill, HelpRequest, Review
import re

class CustomUserCreationForm(UserCreationForm):
    """Form for user registration"""
    
    class Meta:
        model = CustomUser
        fields = ('username', 'first_name', 'last_name', 'email', 'college_name', 'phone_number', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Username'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First Name'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last Name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'College Email'
            }),
            'college_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'College Name'
            }),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone number (optional)'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})
        # Show helpful password rules from Django's validators
        self.fields['password1'].help_text = password_validators_help_text_html()
    
    def clean_email(self):
        """Validate college email domain"""
        email = self.cleaned_data.get('email')
        if email:
            # Relaxed: accept any valid email format, only enforce uniqueness
            if CustomUser.objects.filter(email=email).exists():
                raise forms.ValidationError("This email is already registered.")
        return email


class CustomUserChangeForm(UserChangeForm):
    """Form for user profile updates"""
    
    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'bio', 'phone_number', 'college_name', 'profile_picture')
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control'}),
            'college_name': forms.TextInput(attrs={'class': 'form-control'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'}),
        }


class SkillOfferForm(forms.ModelForm):
    """Form for offering skills"""
    
    class Meta:
        model = Skill
        fields = ('skill_name', 'category', 'description', 'hours_offered', 'hourly_credits')
        widgets = {
            'skill_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Python Tutorial'
            }),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe what you can help with...'
            }),
            'hours_offered': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '1',
                'min': '1'
            }),
            'hourly_credits': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '1',
                'min': '1'
            }),
        }


class HelpRequestForm(forms.ModelForm):
    """Form for requesting help"""
    category = forms.ChoiceField(
        required=True,
        choices=Skill.CATEGORY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    class Meta:
        model = HelpRequest
        fields = ('title', 'category', 'description', 'hours_needed', 'credits_offered')
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Need help with Django'
            }),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe what you need help with...'
            }),
            'hours_needed': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '1',
                'min': '1'
            }),
            'credits_offered': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '1',
                'min': '1'
            }),
        }


class ReviewForm(forms.ModelForm):
    """Form for leaving reviews"""
    
    class Meta:
        model = Review
        fields = ('rating', 'comment')
        widgets = {
            'rating': forms.RadioSelect(choices=[(i, f"{i} Star{'s' if i != 1 else ''}") for i in range(1, 6)],
                                       attrs={'class': 'form-check-input'}),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Share your experience...'
            }),
        }


class SearchForm(forms.Form):
    """Form for searching skills and help"""
    
    query = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search skills, topics...'
        })
    )
    category = forms.ChoiceField(
        required=False,
        choices=[('', 'All Categories')] + Skill.CATEGORY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )


class MessageForm(forms.ModelForm):
    class Meta:
        from core.models import Message
        model = Message
        fields = ('content',)
        widgets = {
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Write a message...'})
        }