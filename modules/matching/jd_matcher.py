import json
from modules.matching.similarity_engine import ResumeJDSimilarityEngine
from modules.ai.groq_client import GroqAIClient
from utils.logger import logger

class JobDescriptionMatcher:
    """
    Evaluates candidate text properties against structural job expectations 
    using vector similarity scores and localized LLM inference sweeps.
    """
    def __init__(self) -> None:
        self.similarity_engine = ResumeJDSimilarityEngine()
        self.ai_client = GroqAIClient()

    async def analyze_fit_async(self, resume_text: str, jd_text: str) -> dict:
        """
        Executes parallel algorithmic calculations and deep semantic passes 
        to track target keywords and fit metrics.
        """
        if not resume_text.strip() or not jd_text.strip():
            return {"match_percentage": 0.0, "missing_keywords": [], "suitability": "Missing Text"}

        try:
            # 1. Run local mathematical matrix calculation via HuggingFace vectors
            match_rate = self.similarity_engine.compute_match_percentage(resume_text, jd_text)
            
            # 2. Extract specific technical gaps and suitability metrics via Llama 3.3
            system_instruction = (
                "You are an advanced recruitment intelligence system. Compare the provided resume text "
                "against the job description. Identify exact technical keywords, methodologies, or tools "
                "missing from the resume that are heavily requested in the job description. "
                "You MUST respond ONLY with a valid JSON object matching this schema:\n"
                "{\n"
                "  \"missing_keywords\": [\"keyword1\", \"keyword2\"],\n"
                "  \"suitability_summary\": \"A short 2-3 sentence overview of candidate role alignment.\"\n"
                "}"
            )
            
            user_payload = (
                f"Target Job Description:\n{jd_text}\n\n"
                f"Candidate Resume Text:\n{resume_text}\n\n"
                f"JSON Extraction:"
            )
            
            logger.info("Dispatching resume gap analysis payload sequence to Groq...")
            ai_response = await self.ai_client.generate_inference_async(system_instruction, user_payload, temperature=0.1)
            
            # Sanitize and extract JSON block smoothly
            clean_json = ai_response.strip().replace("```json", "").replace("```", "")
            parsed_analysis = json.loads(clean_json)
            
            return {
                "match_percentage": match_rate,
                "missing_keywords": parsed_analysis.get("missing_keywords", []),
                "suitability_summary": parsed_analysis.get("suitability_summary", "Analysis complete.")
            }

        except Exception as e:
            logger.error(f"Error executing JD matching framework pipeline: {str(e)}")
            return {
                "match_percentage": 50.0,
                "missing_keywords": ["Error extracting tool stack indices"],
                "suitability_summary": "Calculations fell back due to an internal system fault trace."
            }