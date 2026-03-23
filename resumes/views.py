from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from .forms import ResumeUploadForm
from .models import Resume

from .services.parser_service import ResumeParserService
from .services.analysis_service import ResumeAnalysisService

@login_required
def upload_resume(request):
    
    if request.user.role != 'candidate':
        return HttpResponseForbidden("Only candidates can upload a resume.")
        
    if request.method == 'POST':
        
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.candidate = request.user
            resume.save() # Save first to ensure file is accessible
            
            try:
                # Process the resume
                parsed_data = ResumeParserService.parse(resume.file)
                resume.extracted_text = parsed_data['extracted_text']
                resume.skills = parsed_data['skills']
                resume.projects = parsed_data['projects']
                resume.experience_years = parsed_data['experience_years']
                
                # Perform analysis
                analysis_data = ResumeAnalysisService.analyze(resume)
                resume.resume_score = analysis_data['resume_score']
                
                resume.save()
                
                messages.success(request, "Resume uploaded, parsed, and analyzed successfully!")
            except Exception as e:
                messages.error(request, f"Resume uploaded but processing failed: {str(e)}")
            
            return redirect('dashboard')
        else:
            messages.error(request, "Please correct the errors with the uploaded file.")
    else:
        form = ResumeUploadForm()
        
    return render(request, 'resumes/upload_resume.html', {'form': form})
