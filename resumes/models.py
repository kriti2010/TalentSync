import logging
import PyPDF2
from io import BytesIO
from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

logger = logging.getLogger(__name__)

import django.utils.timezone

class Resume(models.Model):
    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='resume_set',
        limit_choices_to={'role': 'candidate'}
    )
    file = models.FileField(
        upload_to='resumes/',
        help_text=_("Upload your resume in PDF format."),
        null=True,
        blank=True
    )
    extracted_text = models.TextField(
        blank=True,
        null=True,
        help_text=_("Raw text extracted from the PDF.")
    )
    skills = models.JSONField(
        default=list,
        blank=True,
        null=True,
        help_text=_("Extracted skills as a list.")
    )
    projects = models.JSONField(
        default=list,
        blank=True,
        null=True,
        help_text=_("Extracted projects as a list.")
    )
    experience_years = models.FloatField(
        default=0.0,
        null=True,
        blank=True,
        help_text=_("Calculated years of experience.")
    )
    resume_score = models.FloatField(
        default=0.0,
        null=True,
        blank=True,
        help_text=_("Overall resume quality score.")
    )
    created_at = models.DateTimeField(default=django.utils.timezone.now)

    def __str__(self) -> str:
        return f"{self.candidate.username} Resume ({self.created_at.strftime('%Y-%m-%d')})"

    class Meta:
        ordering = ['-created_at']
