import logging
from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from .ai_agent import evaluate_resume

logger = logging.getLogger(__name__)


class Job(models.Model):
    
    title = models.CharField(max_length=255)
    description = models.TextField()
    required_skills = models.TextField(
        help_text=_("Comma separated skills required for the job")
    )
    recruiter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='posted_jobs',
        limit_choices_to={'role': 'recruiter'}
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.title


class Application(models.Model):
    
    class StatusChoices(models.TextChoices):
        APPLIED = 'applied', _('Applied')
        SHORTLISTED = 'shortlisted', _('Shortlisted')
        ACCEPTED = 'accepted', _('Accepted')
        REJECTED = 'rejected', _('Rejected')

    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='applications',
        limit_choices_to={'role': 'candidate'},
        db_index=True
    )
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='applications',
        db_index=True
    )
    resume = models.ForeignKey(
        'resumes.Resume',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='applications'
    )
    match_score = models.FloatField(
        default=0.0,
        help_text=_("Match percentage calculated against the job requirements."),
        db_index=True
    )
    ai_match_explanation = models.TextField(
        blank=True,
        help_text=_("Brief explanation about the match score.")
    )
    status = models.CharField(
        max_length=20,
        choices=StatusChoices.choices,
        default=StatusChoices.APPLIED
    )
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('candidate', 'job')
        verbose_name = _('application')
        verbose_name_plural = _('applications')

    def __str__(self) -> str:
        return f"{self.candidate.username} - {self.job.title}"

    def save(self, *args, **kwargs):
        if not self.resume:
            # Associate the latest resume if not provided
            from resumes.models import Resume
            self.resume = Resume.objects.filter(candidate=self.candidate).first()

        try:
            self._calculate_match_score()
        except Exception as e:
            logger.error(f"Failed to calculate match score for candidate {self.candidate.id} and job {self.job.id}: {str(e)}")
            self.match_score = 0.0
            self.ai_match_explanation = f"Error calculating score: {str(e)}"

        super().save(*args, **kwargs)

    def _calculate_match_score(self):
        if not self.resume or not self.job.required_skills:
            self.match_score = 0.0
            self.ai_match_explanation = "Missing resume data or job requirements."
            return

        from resumes.services.matching_service import MatchingService
        self.match_score = MatchingService.calculate_match_score(self.resume, self.job)
        self.ai_match_explanation = f"Match score of {self.match_score}% based on skill overlap."
