import os
import json
from pathlib import Path
from groq import Groq
from utils.logger import logger

class CareerIntelligenceEngine:
    """
    Analyzes extracted resume text and uses Groq Llama 3.3 to algorithmically 
    generate personalized career trajectories, certifications, and project ideas.
    """
    def generate_career_roadmap(self, resume_text: str) -> dict:
        """Processes the resume text through Llama 3.3 to fetch a structured JSON roadmap."""
        
        # 1. Force explicit loading of the .env file to prevent Streamlit scope leaks!
        if not os.getenv("GROQ_API_KEY"):
            try:
                from dotenv import load_dotenv
                root_path = Path(__file__).resolve().parent.parent.parent / '.env'
                load_dotenv(dotenv_path=root_path)
            except Exception:
                pass

        api_key = os.getenv("GROQ_API_KEY")
        model_id = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
        
        if not api_key:
            print("🚨 ERROR: GROQ_API_KEY is missing even after forcing .env load!")
            return self._get_fallback()

        system_prompt = """
        You are an elite Career Advisor AI. Analyze the provided resume text and map out a strategic career roadmap for this specific candidate.
        You MUST respond ONLY in valid JSON.
        
        Your JSON response must contain exactly these three keys:
        - "recommended_roles": [An array of 3 specific job titles perfect for this candidate's exact background]
        - "certification_targets": [An array of 3 highly relevant industry certifications they should pursue next]
        - "critical_project_ideas": [An array of 2 unique, impressive portfolio project ideas that utilize their exact tech stack]
        """

        try:
            # 2. Native, direct client initialization
            client = Groq(api_key=api_key)
            
            response = client.chat.completions.create(
                model=model_id,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Candidate Resume Text:\n{resume_text}"}
                ],
                temperature=0.5,
                response_format={"type": "json_object"}
            )
            
            output_string = response.choices[0].message.content
            print("✅ SUCCESS: Groq API generated a dynamic roadmap!")
            return json.loads(output_string)
            
        except Exception as e:
            print(f"🚨 GROQ API FAILURE IN CAREER ADVISOR: {str(e)}")
            logger.error(f"Career Advisor LLM Failure: {str(e)}")
            return self._get_fallback()

    def _get_fallback(self) -> dict:
        """Safety fallback if the internet or API fails."""
        return {
            "recommended_roles": ["Fallback Engineer", "System Architect", "Technical Lead"],
            "certification_targets": ["AWS Certified Solutions Architect", "CKA: Kubernetes", "Terraform Associate"],
            "critical_project_ideas": ["Distributed Microservices Event Engine", "Cloud-Native API Gateway"]
        }