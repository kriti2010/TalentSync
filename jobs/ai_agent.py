import os
import json
from google import genai
from google.genai import types
from django.conf import settings

def evaluate_resume(resume_text, job_requirements):
   
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    
    if not api_key:
        return {
            "match_score": 0,
            "brief_explanation": "Gemini API integration is not configured. AI evaluation skipped."
        }
        
    try:
        
        client = genai.Client(api_key=api_key)
        
        prompt = f"""
        You are an expert technical recruiter and ATS (Applicant Tracking System) AI.
        Your task is to evaluate a candidate's resume against a specific job's requirements.
        
        Job Requirements:
        {job_requirements}
        
        Candidate's Resume Text (Extracted Skills/Keywords):
        {resume_text}
        
        Please provide a match score from 0 to 100 representing how well the candidate fits the requirements.
        Also provide a very brief (2-3 sentences max) explanation of your reasoning for the score.
        Do not include markdown or formatting, just plain text for the explanation.
        """
        
        response = client.models.generate_content(
            model='gemini-flash-latest',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "match_score": types.Schema(
                            type=types.Type.INTEGER, 
                            description="A score from 0 to 100."
                        ),
                        "brief_explanation": types.Schema(
                            type=types.Type.STRING, 
                            description="A short 2-3 sentence explanation."
                        ),
                    },
                    required=["match_score", "brief_explanation"],
                ),
                temperature=0.2, 
            ),
        )
        
        result = json.loads(response.text)
        return result
        
    except Exception as e:
        print(f"Error in evaluate_resume AI Agent: {e}")
        return {
            "match_score": 0,
            "brief_explanation": "An error occurred during AI evaluation."
        }

def generate_chat_response(candidate_skills, available_jobs, user_message):
    
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    
    if not api_key:
        return "I'm sorry, my AI capabilities are currently offline (API key missing)."
        
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = f"""
        You are a helpful, professional AI Job Assistant for the TalentSync platform.
        You are chatting directly with a candidate.
        
        Candidate's Extracted Skills:
        {candidate_skills}
        
        Currently Available Jobs (Format: ID - Title - Skills Required):
        {available_jobs}
        
        Candidate says: "{user_message}"
        
        Based on their skills and the available jobs, provide a helpful, conversational response.
        If they are asking for recommendations, highlight 1-3 jobs that best match their skills.
        Keep the response concise, punchy, and friendly. Do not use markdown, use plain text as it will be rendered in a simple chat bubble.
        """
        
        response = client.models.generate_content(
            model='gemini-flash-latest',
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7,
            ),
        )
        
        return response.text
        
    except Exception as e:
        import traceback
        print(f"Error in chat AI Agent: {e}")
        traceback.print_exc()
        return f"I'm having trouble connecting to my brain right now: {str(e)}"
