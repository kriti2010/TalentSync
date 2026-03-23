from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Job, Application
from .forms import JobForm
from django.http import HttpResponseForbidden
from django.core.mail import send_mail
from django.conf import settings

@login_required
def post_job(request):
    
    if request.user.role != 'recruiter':
        return HttpResponseForbidden("Only recruiters can post jobs.")
        
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()
            messages.success(request, "Job posted successfully!")
            return redirect('recruiter_jobs')
    else:
        form = JobForm()
        
    return render(request, 'jobs/post_job.html', {'form': form})

@login_required
def recruiter_jobs(request):
    
    if request.user.role != 'recruiter':
        return HttpResponseForbidden("Only recruiters can view their posted jobs.")
        
    jobs = request.user.posted_jobs.all().order_by('-created_at')
    return render(request, 'jobs/recruiter_jobs.html', {'jobs': jobs})

@login_required
def job_list(request):
    
    if request.user.role != 'candidate':
        return HttpResponseForbidden("Only candidates can browse all jobs.")
        
    jobs = Job.objects.all().order_by('-created_at')
    query = request.GET.get('q', '')
    
    if query:
        jobs = jobs.filter(
            Q(title__icontains=query) | Q(required_skills__icontains=query)
        )
    
    
    applied_job_ids = Application.objects.filter(candidate=request.user).values_list('job_id', flat=True)
    
    context = {
        'jobs': jobs,
        'applied_job_ids': applied_job_ids,
        'query': query
    }
    return render(request, 'jobs/job_list.html', context)

@login_required
def apply_job(request, job_id):
    
    if request.user.role != 'candidate':
        return HttpResponseForbidden("Only candidates can apply for jobs.")
        
    job = get_object_or_404(Job, id=job_id)
    
    
    if Application.objects.filter(candidate=request.user, job=job).exists():
        messages.warning(request, "You have already applied for this job.")
        return redirect('job_list')
        
    if request.method == 'POST':
        
        Application.objects.create(
            candidate=request.user,
            job=job
        )
        messages.success(request, f"Successfully applied for {job.title}!")
        return redirect('job_list')
        
    
    return render(request, 'jobs/apply_job_confirm.html', {'job': job})

@login_required
def applicant_detail(request, application_id):
    
    if request.user.role != 'recruiter':
        return HttpResponseForbidden("Only recruiters can view applicant details.")
        
    application = get_object_or_404(Application, id=application_id)
    
    if application.job.recruiter != request.user:
        return HttpResponseForbidden("You cannot view applications for a job you did not post.")
        
    return render(request, 'jobs/applicant_detail.html', {'application': application})

@login_required
def update_application_status(request, application_id, new_status):
    
    if request.user.role != 'recruiter':
        return HttpResponseForbidden("Only recruiters can update application statuses.")
        
    application = get_object_or_404(Application, id=application_id)
    
    if application.job.recruiter != request.user:
        return HttpResponseForbidden("You cannot modify applications for a job you did not post.")
        
    valid_statuses = dict(Application.StatusChoices.choices).keys()
    if new_status not in valid_statuses:
        messages.error(request, "Invalid status update.")
        return redirect('dashboard')
        
    application.status = new_status
    application.save()
    
    try:
        subject = f"Update on your application for {application.job.title}"
        message = f"Hello {application.candidate.username},\n\nYour application status for '{application.job.title}' has been updated to: {application.get_status_display().upper()}.\n\nBest regards,\nThe TalentSync Team"
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [application.candidate.email],
            fail_silently=False,
        )
    except Exception as e:
        
        print(f"Failed to send email: {e}")
    
    messages.success(request, f"Application for {application.candidate.username} marked as {application.get_status_display()}. Notification email sent.")
    
    return redirect(request.META.get('HTTP_REFERER', 'dashboard'))