from django import forms
from django.core.exceptions import ValidationError
import os
from .models import Resume

class ResumeUploadForm(forms.ModelForm):
    
    class Meta:
        model = Resume
        fields = ['file']
        widgets = {
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf'
            })
        }

    def clean_file(self):
       
        file = self.cleaned_data.get('file', False)
        
        if file:
            
            extension = os.path.splitext(file.name)[1].lower()
            if extension != '.pdf':
                raise ValidationError("Only PDF files are supported.")
                
        return file
