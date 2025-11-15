from django import forms
from django.contrib.auth.models import User
from .models import Investigation, InvestigationNote, SuspectInformation

class InvestigationForm(forms.ModelForm):
    """Form for creating investigation"""
    
    class Meta:
        model = Investigation
        fields = ['investigation_status', 'findings', 'actions_taken', 'leads', 'team_members']
        widgets = {
            'findings': forms.Textarea(attrs={'rows': 4}),
            'actions_taken': forms.Textarea(attrs={'rows': 4}),
            'leads': forms.Textarea(attrs={'rows': 4}),
            'team_members': forms.CheckboxSelectMultiple(),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filter team members to only show officers
        self.fields['team_members'].queryset = User.objects.filter(profile__user_type='officer')
        
        for field in self.fields:
            if field != 'team_members':
                self.fields[field].widget.attrs.update({'class': 'form-control'})


class InvestigationUpdateForm(forms.ModelForm):
    """Form for updating investigation"""
    
    class Meta:
        model = Investigation
        fields = ['investigation_status', 'findings', 'actions_taken', 'leads', 'team_members']
        widgets = {
            'findings': forms.Textarea(attrs={'rows': 4}),
            'actions_taken': forms.Textarea(attrs={'rows': 4}),
            'leads': forms.Textarea(attrs={'rows': 4}),
            'team_members': forms.CheckboxSelectMultiple(),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['team_members'].queryset = User.objects.filter(profile__user_type='officer')
        
        for field in self.fields:
            if field != 'team_members':
                self.fields[field].widget.attrs.update({'class': 'form-control'})


class InvestigationNoteForm(forms.ModelForm):
    """Form for adding investigation notes"""
    
    class Meta:
        model = InvestigationNote
        fields = ['note', 'is_confidential']
        widgets = {
            'note': forms.Textarea(attrs={'rows': 5}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['note'].widget.attrs.update({'class': 'form-control'})


class SuspectInformationForm(forms.ModelForm):
    """Form for adding suspect information"""
    
    class Meta:
        model = SuspectInformation
        fields = [
            'name', 'alias', 'age_estimate', 'gender', 'description',
            'last_known_location', 'photo', 'arrested', 'arrest_date'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'arrest_date': forms.DateInput(attrs={'type': 'date'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if field not in ['arrested', 'photo']:
                self.fields[field].widget.attrs.update({'class': 'form-control'})