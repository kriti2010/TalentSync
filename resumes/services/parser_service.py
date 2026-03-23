import re
import PyPDF2
from io import BytesIO

class ResumeParserService:
    """
    Service responsible for extracting text from PDF resumes and 
    identifying key structured data like skills, projects, and experience.
    """
    
    # A simple predefined skill database
    SKILL_DATABASE = [
        'Python', 'Django', 'React', 'JavaScript', 'SQL', 'PostgreSQL', 
        'AWS', 'Docker', 'Kubernetes', 'Machine Learning', 'Data Science',
        'Java', 'C++', 'HTML', 'CSS', 'Git', 'REST API', 'GraphQL',
        'TypeScript', 'Next.js', 'NoSQL', 'Redis', 'Celery', 'NLP'
    ]

    @staticmethod
    def extract_text(file):
        """Extracts text from a PDF file."""
        text = ""
        try:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + " "
        except Exception as e:
            # In a real app, use logger here
            print(f"Error extracting text: {e}")
        return text

    @classmethod
    def identify_skills(cls, text):
        """Identifies skills from the predefined skill database."""
        found_skills = []
        for skill in cls.SKILL_DATABASE:
            # Use regex for word boundary matching
            if re.search(rf'\b{re.escape(skill)}\b', text, re.IGNORECASE):
                found_skills.append(skill)
        return list(set(found_skills))

    @staticmethod
    def identify_projects(text):
        """
        Identifies projects based on common project headers 
        and keyword patterns.
        """
        projects = []
        # Simple heuristic: Look for lines that look like project titles
        # or sections following 'Projects' header
        project_match = re.search(r'(?i)projects?\s*[:\-]?\s*(.*?)(?:\n\n|\n[A-Z]|$)', text, re.DOTALL)
        if project_match:
            project_text = project_match.group(1)
            # Split by bullet points or common separators
            potential_projects = re.split(r'[\u2022\*\-\n]+', project_text)
            projects = [p.strip() for p in potential_projects if len(p.strip()) > 10]
        
        return projects[:5] # Limit to top 5 for simplicity

    @staticmethod
    def extract_experience_years(text):
        """Extracts total years of experience using regex."""
        # Look for patterns like "5 years", "3+ years", "Experience: 10 years"
        experience_patterns = [
            r'(\d+)\s*\+?\s*years?\s*of\s*experience',
            r'experience\s*[:\-]?\s*(\d+)\s*\+?\s*years?',
            r'(\d+)\s*\+?\s*years?\s*exp'
        ]
        
        for pattern in experience_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return float(match.group(1))
                except ValueError:
                    continue
        
        # Fallback heuristic: calculate years based on date ranges if complex regex used
        # For now, return 0.0 if not found
        return 0.0

    @classmethod
    def parse(cls, file):
        """Main method to parse a resume file and return structured data."""
        text = cls.extract_text(file)
        return {
            'extracted_text': text,
            'skills': cls.identify_skills(text),
            'projects': cls.identify_projects(text),
            'experience_years': cls.extract_experience_years(text)
        }
