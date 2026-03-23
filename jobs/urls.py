from django.urls import path
from .views import post_job, recruiter_jobs, job_list, apply_job, applicant_detail, update_application_status

urlpatterns = [
    path('post/', post_job, name='post_job'),
    path('my-jobs/', recruiter_jobs, name='recruiter_jobs'),
    path('all/', job_list, name='job_list'),
    path('apply/<int:job_id>/', apply_job, name='apply_job'),
    path('applicant/<int:application_id>/', applicant_detail, name='applicant_detail'),
    path('applicant/<int:application_id>/status/<str:new_status>/', update_application_status, name='update_application_status'),
]   