class ResumeAnalysisService:
    """
    Service responsible for analyzing a resume and calculating scores,
    detecting missing skills, and providing improvement suggestions.
    """

    @staticmethod
    def calculate_resume_score(resume_data):
        """
        Calculates a score (0-100) based on diversity, experience, and projects.
        """
        score = 0
        
        # Skill diversity (up to 40 points)
        skills_count = len(resume_data.get('skills', []))
        score += min(skills_count * 4, 40)
        
        # Experience (up to 30 points)
        experience = resume_data.get('experience_years', 0)
        score += min(experience * 5, 30)
        
        # Projects (up to 30 points)
        projects_count = len(resume_data.get('projects', []))
        score += min(projects_count * 6, 30)
        
        return float(score)

    @staticmethod
    def generate_feedback(resume, job=None):
        """
        Generates strengths, missing skills, and improvement suggestions.
        """
        strengths = []
        suggestions = []
        missing_skills = []

        # Analyze strengths
        if len(resume.skills) > 10:
            strengths.append("High skill diversity")
        if resume.experience_years > 5:
            strengths.append("Significant professional experience")
        if len(resume.projects) >= 3:
            strengths.append("Strong project portfolio")

        # Basic suggestions if no job is provided
        if not resume.skills:
            suggestions.append("Add more technical skills to your profile.")
        if not resume.projects:
            suggestions.append("Include links or descriptions for your side projects.")
        if resume.experience_years == 0:
            suggestions.append("Highlight internships or volunteer work if you lack full-time experience.")

        # Job-specific analysis
        if job:
            job_skills = [s.strip().lower() for s in job.required_skills.split(',') if s.strip()]
            candidate_skills = [s.lower() for s in resume.skills]
            
            missing_skills = [s for s in job_skills if s not in candidate_skills]
            
            if missing_skills:
                suggestions.append(f"To improve your chances for this role, consider learning: {', '.join(missing_skills[:3])}")
            else:
                strengths.append("Matches all primary job requirements")

        return {
            'strengths': strengths,
            'missing_skills': missing_skills,
            'suggestions': suggestions
        }

    @classmethod
    def analyze(cls, resume, job=None):
        """Main method to perform a full analysis."""
        score = cls.calculate_resume_score({
            'skills': resume.skills,
            'experience_years': resume.experience_years,
            'projects': resume.projects
        })
        feedback = cls.generate_feedback(resume, job)
        
        return {
            'resume_score': score,
            **feedback
        }
