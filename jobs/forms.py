from django import forms
from .models import Job

class JobForm(forms.ModelForm):
    
    class Meta:
        model = Job
        fields = ['title', 'description', 'required_skills']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Senior Software Engineer'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Enter the job description and responsibilities...'
            }),
            'required_skills': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Python, Django, REST, PostgreSQL (comma separated)'
            }),
        }