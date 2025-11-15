from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import UserProfile


class UserRegistrationForm(UserCreationForm):
    """User registration form"""
    user_type = forms.ChoiceField(
        choices=[('citizen', 'Citizen'), ('officer', 'Law Enforcement Officer')],
        required=True,
        widget=forms.RadioSelect
    )
    
    class Meta:
        model = UserProfile
        fields = ['username', 'password1', 'password2', 'user_type']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})
        self.fields['user_type'].widget.attrs.update({'class': ''})
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = self.cleaned_data['user_type']
        
        if commit:
            user.save()
        
        return user


class UserLoginForm(AuthenticationForm):
    """Custom login form"""
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))


class UserProfileCreationForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ('username', 'email')


class OfficerProfileForm(forms.ModelForm):
    """Additional form for officer-specific information"""
    
    class Meta:
        model = UserProfile
        fields = ['badge_number', 'department', 'rank']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})