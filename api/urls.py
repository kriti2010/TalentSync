from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, JobViewSet, ApplicationViewSet, JobChatbotView

router = DefaultRouter()


router.register(r'users', UserViewSet, basename='user')
router.register(r'jobs', JobViewSet, basename='job')
router.register(r'applications', ApplicationViewSet, basename='application')

urlpatterns = router.urls + [
    path('chat/', JobChatbotView.as_view(), name='api-chat'),
]
