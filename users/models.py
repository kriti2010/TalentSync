from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class CustomUser(AbstractUser):
    
    class RoleChoices(models.TextChoices):
        CANDIDATE = 'candidate', _('Candidate')
        RECRUITER = 'recruiter', _('Recruiter')

    role = models.CharField(
        max_length=20,
        choices=RoleChoices.choices,
        default=RoleChoices.CANDIDATE,
        help_text=_("Specifies whether the user is a Candidate or a Recruiter.")
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text=_("The timestamp when the user registered.")
    )

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')

    def __str__(self) -> str:
        
        return f"{self.username} - {self.get_role_display()}"


class UserProfile(models.Model):
    
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, help_text=_("A short biography about you."))
    portfolio_url = models.URLField(blank=True, help_text=_("Link to your personal website or portfolio."))
    linkedin_url = models.URLField(blank=True, help_text=_("Link to your LinkedIn profile."))

    def __str__(self):
        return f"{self.user.username}'s Profile"

from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=CustomUser)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=CustomUser)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'profile'):
        instance.profile.save()

