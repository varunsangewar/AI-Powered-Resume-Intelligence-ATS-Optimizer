import os
from pathlib import Path
from groq import Groq
from utils.logger import logger

class AIResumeRewriterEngine:
    """
    Formulates context-focused instructions to transform standard profile
    descriptions into impact-driven, metrics-oriented text blocks natively.
    """
    def __init__(self):
        # Enforce manual .env loading directly from root pathing if variables leak
        if not os.getenv("GROQ_API_KEY"):
            try:
                from dotenv import load_dotenv
                root_path = Path(__file__).resolve().parent.parent.parent / '.env'
                load_dotenv(dotenv_path=root_path)
            except Exception:
                pass

        self.api_key = os.getenv("GROQ_API_KEY")
        self.model_id = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        
        # Instantiate the native client safely
        if self.api_key:
            self.client = Groq(api_key=self.api_key)
        else:
            self.client = None

    def optimize_text_block(self, target_text: str, focus_area: str) -> str:
        """Dispatches text transformation requests using an explicit runtime channel."""
        if not target_text.strip():
            return "Please provide an active statement block or paragraph description to optimize."

        if not self.client:
            logger.error("Groq Client initialization failed due to missing GROQ_API_KEY environment context.")
            return f"Optimization layer bypass fallback (Missing API Key Context): {target_text}"

        system_instruction = (
            f"You are an expert technical editor specializing in ATS compliance optimization. "
            f"Your job is to rewrite the user's provided description focusing on: '{focus_area}'. "
            f"Follow these strict engineering rules:\n"
            f"1. Begin every single bullet point or line with a strong, definitive action verb "
            f"(e.g., 'Spearheaded', 'Architected', 'Optimized', 'Engineered').\n"
            f"2. Quantify achievements and project outcomes using metrics wherever possible (e.g., 'improving performance by 25%').\n"
            f"3. Eliminate passive descriptions and weak corporate buzzwords.\n"
            f"4. Output ONLY the finalized optimized rewrite text. Do not include intros, notes, or explanations."
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model_id,
                messages=[
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": target_text}
                ],
                temperature=0.3
            )
            
            output = response.choices[0].message.content
            if output:
                return output.strip()
            return target_text

        except Exception as system_fault:
            logger.error(f"Native AI Rewriter communication failure: {str(system_fault)}")
            return f"Optimization layer bypass fallback (API Transmission Error): {target_text}"