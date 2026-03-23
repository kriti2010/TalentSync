from django.db.models import F, ExpressionWrapper, FloatField

class MatchingService:
    """
    Service responsible for matching candidate resumes with job requirements.
    """

    @staticmethod
    def calculate_match_score(resume, job):
        """
        Calculates a match percentage (0-100) based on skill overlap.
        """
        if not job.required_skills or not resume.skills:
            return 0.0

        job_skills = set([s.strip().lower() for s in job.required_skills.split(',') if s.strip()])
        candidate_skills = set([s.lower() for s in resume.skills])

        if not job_skills:
            return 100.0 # No requirements means perfect match? Or maybe 0.

        intersection = job_skills.intersection(candidate_skills)
        match_percentage = (len(intersection) / len(job_skills)) * 100
        
        # Add a small bonus for experience if relevant (optional)
        # weightage could be 80% skills, 20% experience
        
        return round(float(match_percentage), 2)

    @staticmethod
    def rank_candidates(job):
        """
        Ranks candidates who applied to a specific job by their match score.
        Uses Application model.
        """
        from jobs.models import Application
        return Application.objects.filter(job=job).select_related('candidate', 'resume').order_by('-match_score')
