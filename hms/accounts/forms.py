from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User

class SignUpForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=User.ROLE_CHOICES,
        widget=forms.RadioSelect,
        label="Register as"
    )
    
    class Meta:
        model = User
        fields = ('username', 'email', 'role', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add CSS classes and help text
        self.fields['username'].widget.attrs.update({'class': 'form-control'})
        self.fields['email'].widget.attrs.update({'class': 'form-control'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})
        
        # Add help text for password requirements
        self.fields['password1'].help_text = (
            '<ul class="form-text text-muted" style="font-size: 0.8em;">'
            '<li>Your password must contain at least 8 characters</li>'
            '<li>Your password can\'t be too similar to your other personal information</li>'
            '<li>Your password can\'t be a commonly used password</li>'
            '<li>Your password can\'t be entirely numeric</li>'
            '</ul>'
        )