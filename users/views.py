from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm, UserProfileForm
from .models import UserProfile

def register_view(request):
    
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Registration successful. Welcome, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = CustomUserCreationForm()

    return render(request, 'auth/register.html', {'form': form})


class CustomLoginView(LoginView):
    
    template_name = 'auth/login.html'
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    
    next_page = 'login'


from jobs.models import Application
from resumes.models import Resume
from resumes.services.analysis_service import ResumeAnalysisService

@login_required
def dashboard_view(request):
    
    user_role = getattr(request.user, 'role', None)
    
    if user_role == 'candidate':
        resumes = Resume.objects.filter(candidate=request.user)
        latest_resume = resumes.first()
        resume_analysis = None
        
        if latest_resume:
            # We can use the cached score or re-calculate
            resume_analysis = ResumeAnalysisService.analyze(latest_resume)
            
        context = {
            'resumes': resumes,
            'latest_resume': latest_resume,
            'resume_analysis': resume_analysis,
            'applications': request.user.applications.select_related('job', 'job__recruiter').all()
        }
        return render(request, 'candidate/dashboard.html', context)
        
    elif user_role == 'recruiter':
        posted_jobs = request.user.posted_jobs.all()
        total_jobs = posted_jobs.count()
        
        # Get all applications for jobs posted by this recruiter, with match score ranking
        all_applications = Application.objects.filter(
            job__recruiter=request.user
        ).select_related('candidate', 'job', 'resume').order_by('-match_score')
        
        total_applicants = all_applications.count()
        
        # Group applications by job if needed, or just send the flat list
        context = {
            'total_jobs': total_jobs,
            'total_applicants': total_applicants,
            'applications': all_applications,
            'posted_jobs': posted_jobs
        }
        return render(request, 'recruiter/dashboard.html', context)
    else:
        messages.warning(request, "Your account does not have an assigned candidate or recruiter role.")
        from django.contrib.auth import logout
        logout(request)
        return redirect('login')


@login_required
def profile_view(request):
    
    profile, created = UserProfile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('profile')
        else:
            messages.error(request, "There was an error updating your profile.")
    else:
        form = UserProfileForm(instance=profile)

    return render(request, 'users/profile.html', {'form': form})