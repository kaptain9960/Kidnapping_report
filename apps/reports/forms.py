from django import forms
from .models import Report, Evidence, Witness
from django.contrib.auth import get_user_model

User = get_user_model()


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['title', 'description', 'category', 'location', 'incident_date', 'attachment']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter report title',
                'required': 'required'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe the incident in detail',
                'rows': 5,
                'required': 'required'
            }),
            'category': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Kidnapping, Missing Person'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Location of incident'
            }),
            'incident_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'attachment': forms.FileInput(attrs={
                'class': 'form-control'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ensure title and description are marked as required
        self.fields['title'].required = True
        self.fields['description'].required = True


class EvidenceForm(forms.ModelForm):
    class Meta:
        model = Evidence
        fields = ['title', 'description', 'file']


class WitnessForm(forms.ModelForm):
    class Meta:
        model = Witness
        fields = ['full_name', 'contact_info', 'statement', 'is_verified']


class StatusUpdateForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['status']


class AssignOfficerForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['assigned_officer']
