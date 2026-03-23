from rest_framework import viewsets, permissions
from rest_framework.authentication import TokenAuthentication

from users.models import CustomUser
from jobs.models import Job, Application
from resumes.models import Resume
from jobs.ai_agent import generate_chat_response
from .serializers import UserSerializer, JobSerializer, ApplicationSerializer

class UserViewSet(viewsets.ModelViewSet):
    
    queryset = CustomUser.objects.all().order_by('-date_joined')
    serializer_class = UserSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

class JobViewSet(viewsets.ModelViewSet):
   
    queryset = Job.objects.all().order_by('-created_at')
    serializer_class = JobSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        
        serializer.save(recruiter=self.request.user)

class ApplicationViewSet(viewsets.ModelViewSet):
   
    queryset = Application.objects.all().order_by('-applied_at')
    serializer_class = ApplicationSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        
        serializer.save(candidate=self.request.user)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authentication import SessionAuthentication

class JobChatbotView(APIView):
    
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if request.user.role != 'candidate':
            return Response({"error": "Only candidates can use the job assistant."}, status=status.HTTP_403_FORBIDDEN)
            
        user_message = request.data.get('message', '')
        if not user_message:
            return Response({"error": "Message is required."}, status=status.HTTP_400_BAD_REQUEST)
            
        resume = request.user.resume_set.order_by('-created_at').first()
        extracted_skills = ", ".join(resume.skills) if resume and resume.skills else "No skills extracted yet."
        
        
        jobs = Job.objects.all().order_by('-created_at')[:20]  
        jobs_summary = "\n".join([f"ID:{j.id} - {j.title} - Required: {j.required_skills}" for j in jobs])
        
        if not jobs_summary:
            jobs_summary = "No jobs currently available."
            
        
        bot_response = generate_chat_response(extracted_skills, jobs_summary, user_message)
        
        return Response({"response": bot_response})
