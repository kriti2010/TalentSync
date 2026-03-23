import logging
from rest_framework import serializers
from users.models import CustomUser
from jobs.models import Job, Application

logger = logging.getLogger(__name__)

class UserSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'email', 'role', 'created_at']
        read_only_fields = ['id', 'username', 'email', 'role', 'created_at']


class JobSerializer(serializers.ModelSerializer):
    
    recruiter_details = UserSerializer(source='recruiter', read_only=True)
    
    class Meta:
        model = Job
        fields = [
            'id', 'title', 'description', 
            'required_skills', 'recruiter', 
            'recruiter_details', 'created_at'
        ]
        read_only_fields = ['created_at', 'recruiter_details']
        
    def create(self, validated_data):
        
        return Job.objects.create(**validated_data)


class ApplicationSerializer(serializers.ModelSerializer):
    
    candidate_details = UserSerializer(source='candidate', read_only=True)
    job_details = JobSerializer(source='job', read_only=True)
    
    class Meta:
        model = Application
        fields = [
            'id', 'candidate', 'candidate_details', 
            'job', 'job_details', 
            'match_score', 'status', 'applied_at'
        ]
        read_only_fields = ['match_score', 'applied_at', 'candidate_details', 'job_details']
        
    def validate(self, attrs):
       
        candidate = attrs.get('candidate')
        job = attrs.get('job')
        
        if candidate and job:
            if Application.objects.filter(candidate=candidate, job=job).exists():
                raise serializers.ValidationError("This candidate has already applied for this job.")
                
        return attrs
